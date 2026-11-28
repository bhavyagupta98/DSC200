import argparse
import json
import os
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "evaluation" / "agent2.log"
MAX_TEXT_LENGTH = 12_000


def sanitize(value):
    if isinstance(value, str):
        value = value.replace(str(Path.home()), "$HOME")
        if len(value) > MAX_TEXT_LENGTH:
            return value[:MAX_TEXT_LENGTH] + "\n...[truncated]"
        return value
    if isinstance(value, dict):
        return {key: sanitize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    return value


def load_events(session_path):
    events = []
    with session_path.open(encoding="utf-8") as session:
        for line_number, line in enumerate(session, 1):
            try:
                events.append((line_number, json.loads(line)))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number} of {session_path}"
                ) from error
    return events


def find_start(events, marker):
    matches = []
    for index, (_, event) in enumerate(events):
        payload = event.get("payload", {})
        if (
            event.get("type") == "event_msg"
            and payload.get("type") == "user_message"
            and marker in payload.get("message", "")
        ):
            matches.append(index)
    if not matches:
        raise ValueError("Start marker was not found in a Codex user message")
    return matches[-1]


def exported_record(line_number, event, tool_names):
    timestamp = event.get("timestamp")
    event_type = event.get("type")
    payload = event.get("payload", {})
    payload_type = payload.get("type")
    common = {"timestamp": timestamp, "source_line": line_number}

    if event_type == "event_msg" and payload_type == "user_message":
        return {**common, "type": "user_message", "message": payload.get("message")}
    if event_type == "event_msg" and payload_type == "agent_message":
        return {
            **common,
            "type": "assistant_message",
            "phase": payload.get("phase"),
            "message": payload.get("message"),
        }
    if event_type == "response_item" and payload_type == "custom_tool_call":
        call_id = payload.get("call_id")
        tool_names[call_id] = payload.get("name")
        return {
            **common,
            "type": "tool_call",
            "call_id": call_id,
            "tool": payload.get("name"),
            "input": payload.get("input"),
            "status": payload.get("status"),
        }
    if event_type == "response_item" and payload_type == "custom_tool_call_output":
        call_id = payload.get("call_id")
        return {
            **common,
            "type": "tool_result",
            "call_id": call_id,
            "tool": tool_names.get(call_id),
            "output": payload.get("output"),
        }
    if event_type == "event_msg" and payload_type == "patch_apply_end":
        return {
            **common,
            "type": "patch_result",
            "call_id": payload.get("call_id"),
            "status": payload.get("status"),
            "success": payload.get("success"),
            "changes": payload.get("changes"),
        }
    if event_type == "event_msg" and payload_type in {"task_complete", "turn_aborted"}:
        return {
            **common,
            "type": payload_type,
            "duration_ms": payload.get("duration_ms"),
            "reason": payload.get("reason"),
        }
    return None


def export_session(session_path, output_path, marker):
    events = load_events(session_path)
    start = find_start(events, marker)
    tool_names = {}
    records = []
    for line_number, event in events[start:]:
        record = exported_record(line_number, event, tool_names)
        if record is not None:
            records.append(sanitize(record))

    header = {
        "type": "export_metadata",
        "source": "Codex local session history",
        "source_session": session_path.name,
        "start_marker": marker,
        "record_count": len(records),
        "excluded": [
            "system and developer instructions",
            "account identifiers",
            "encrypted reasoning",
            "token and rate-limit events",
            "world state",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(
        f".{output_path.name}.{uuid.uuid4().hex}.tmp"
    )
    try:
        with temporary_path.open("w", encoding="utf-8") as output:
            output.write(json.dumps(header, ensure_ascii=False) + "\n")
            for record in records:
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
        os.replace(temporary_path, output_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return len(records)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Export a sanitized portion of a local Codex JSONL session"
    )
    parser.add_argument("--session", type=Path, required=True)
    parser.add_argument("--start-marker", required=True)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main():
    args = parse_args()
    count = export_session(args.session, args.output, args.start_marker)
    print(f"Exported {count} records to {args.output}")


if __name__ == "__main__":
    main()
