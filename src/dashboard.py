
import argparse

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import pydeck as pdk

from src.analytics import (
    filter_options,
    geographic_hotspots,
    severity_distribution,
    summary_statistics,
    temporal_trends,
)


WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def reset_filters():
    for key in [
        "years",
        "state_hwy",
        "not_state_hwy",
        "not_stated",
        "region",
        "pcf",
        "hotspot_day",
    ]:
        st.session_state.pop(key, None)


def render_dashboard():
    st.caption("TRANSPORTATION · PUBLIC SAFETY")
    st.title("San Diego Traffic Analytics")
    st.write(
        "Explore historical collision patterns, geographic hotspots, "
        "and traffic safety trends across San Diego County."
    )
    st.caption("Data source: SANDAG | 2014–2023")

    # Sidebar filters
    st.sidebar.header("Filters")

    st.sidebar.button(
        "Reset Filters",
        on_click=reset_filters,
        use_container_width=True,
    )

    options = filter_options()

    year_range = st.sidebar.slider(
        "Select years",
        min_value=2014,
        max_value=2023,
        value=(2014, 2023),
        key="years",
    )

    st.sidebar.subheader("Road Type")

    state_hwy = st.sidebar.checkbox(
        "State Highway",
        value=True,
        key="state_hwy",
    )

    not_state_hwy = st.sidebar.checkbox(
        "Not State Highway",
        value=True,
        key="not_state_hwy",
    )

    not_stated = st.sidebar.checkbox(
        "Unstated Road Type",
        value=True,
        key="not_stated",
    )

    st.sidebar.subheader("Locality")

    selected_region = st.sidebar.selectbox(
        "Specific city, town, or reservation in the San Diego area.",
        options=["All Cities"] + options["location"],
        key="region",
    )

    st.sidebar.subheader("Collision Factors")

    selected_pcf = st.sidebar.selectbox(
        "Main contributor to collision.",
        options=["All Factors"] + options["pcf"],
        key="pcf",
    )

    filters = {
        "start_year": year_range[0],
        "end_year": year_range[1],
        "highway_type": [
            value
            for value, selected in [
                ("State Highway", state_hwy),
                ("Not State Highway", not_state_hwy),
                ("Not Stated", not_stated),
            ]
            if selected
        ],
    }

    if selected_region != "All Cities":
        filters["location"] = [selected_region]

    if selected_pcf != "All Factors":
        filters["pcf"] = [selected_pcf]

    # Display active filters
    with st.expander("Active Filters", expanded=True):
        st.write(
            f"**Years:** {year_range[0]}–{year_range[1]} | "
            f"**Locality:** {selected_region}"
        )

        st.write(
            f"**Road types:** "
            f"{', '.join(filters['highway_type']) or 'None'} | "
            f"**Collision factor:** {selected_pcf}"
        )

    # Validate selected filters
    if not filters["highway_type"]:
        st.warning("Please select at least one road type.")
        st.stop()

    summary = summary_statistics(filters)

    if summary["total_collisions"] == 0:
        st.warning(
            "There are no documented collisions with this set of filters. "
            "To resolve this, input a different combination in the sidebar."
        )
        st.stop()

    # Summary metric cards
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Collisions",
        f"{summary['total_collisions']:,}",
        border=True,
    )

    col2.metric(
        "Fatalities",
        f"{summary['total_fatalities']:,}",
        border=True,
    )

    col3.metric(
        "Injuries",
        f"{summary['total_injuries']:,}",
        border=True,
    )

    st.divider()

    # Dashboard tabs
    hotspots, overview, trends, severity = st.tabs([
        "Geographic Hotspots",
        "Overview",
        "Temporal Trends",
        "Collision Severity",
    ])

    # TAB 1: Geographic Hotspots
    with hotspots:
        st.header("Collision Hotspots")

        selected_day = st.selectbox(
            "View hotspots by day of the week",
            options=["All Days"] + WEEKDAYS,
            key="hotspot_day",
        )

        hotspot_filters = filters.copy()

        if selected_day != "All Days":
            hotspot_filters["weekday"] = [selected_day]

        st.caption(
            f"Map filters: {selected_region} · "
            f"{selected_day} · "
            f"{year_range[0]}–{year_range[1]}"
        )

        # Increase geographic precision for individual cities
        grid_size = (
            0.01 if selected_region == "All Cities" else 0.002
        )

        hotspot_df = pd.DataFrame(
            geographic_hotspots(
                filters=hotspot_filters,
                grid_size=grid_size,
                limit=100,
            )
        )

        if not hotspot_df.empty:
            map_df = hotspot_df.rename(
                columns={
                    "latitude_cell": "lat",
                    "longitude_cell": "lon",
                }
            ).copy()

            # Center markers within their geographic grid cells
            map_df["lat"] += grid_size / 2
            map_df["lon"] += grid_size / 2

            # Calculate marker radius before passing data to PyDeck
            map_df["radius"] = (
                map_df["collision_count"] ** 0.5 * 12
            )

            # Interactive collision markers
            layer = pdk.Layer(
                "ScatterplotLayer",
                data=map_df,
                get_position="[lon, lat]",
                get_radius="radius",
                get_fill_color=[200, 30, 50, 140],
                radius_min_pixels=3,
                radius_max_pixels=35,
                pickable=True,
                auto_highlight=True,
            )

            # Automatically center the map on the selected region
            view = pdk.ViewState(
                latitude=float(map_df["lat"].mean()),
                longitude=float(map_df["lon"].mean()),
                zoom=9 if selected_region == "All Cities" else 12,
                pitch=0,
            )

            # Interactive map with hover tooltips
            deck = pdk.Deck(
                layers=[layer],
                initial_view_state=view,
                map_style=(
                    "https://basemaps.cartocdn.com/gl/"
                    "positron-gl-style/style.json"
                ),
                tooltip={
                    "text": (
                        "Collisions: {collision_count}\n"
                        "Fatalities: {total_fatalities}\n"
                        "Injuries: {total_injuries}"
                    )
                },
            )

            st.pydeck_chart(
                deck,
                use_container_width=True,
                height=500,
            )

            st.caption(
                "Hover over a marker to view collision and casualty counts. "
                "Larger markers represent more collisions."
            )

            st.subheader("Top 10 Collision Hotspots")

            st.dataframe(
                hotspot_df.head(10),
                hide_index=True,
            )

        else:
            st.info(
                "No collision hotspots match the selected filters."
            )

        st.caption(
            "Hotspots represent historical collision counts, "
            "not traffic-adjusted accident risk. "
            "Markers represent grid-cell centers, "
            "not exact collision locations."
        )

    # TAB 2: Overview
    with overview:
        st.header("Collision Trends by Year")

        yearly_df = pd.DataFrame(
            temporal_trends("year", filters)
        )

        if not yearly_df.empty:
            st.line_chart(
                yearly_df.set_index("year")["collision_count"]
            )

        st.header("Collision Trends by Month")

        monthly_df = pd.DataFrame(
            temporal_trends("month", filters)
        )

        if not monthly_df.empty:
            st.bar_chart(
                monthly_df.set_index("month")["collision_count"]
            )

    # TAB 3: Temporal Trends
    with trends:
        st.header("Collisions by Hour")

        st.write(
            "Labels are chronological, such that 0 corresponds to 12 A.M. "
            "and 23 corresponds to 11 P.M."
        )

        hourly_df = pd.DataFrame(
            temporal_trends("hour", filters)
        )

        if not hourly_df.empty:
            st.bar_chart(
                hourly_df.set_index("hour")["collision_count"]
            )

        st.header("Collisions by Day of the Week")

        weekday_df = pd.DataFrame(
            temporal_trends("weekday", filters)
        )

        if not weekday_df.empty:
            weekday_df = weekday_df.set_index("weekday").reindex(
                WEEKDAYS,
                fill_value=0,
            )

            st.bar_chart(weekday_df["collision_count"])

        # Day-of-week and hour heatmap
        st.header("Collision Heatmap by Day and Hour")

        st.write(
            "Darker colors indicate a higher number of historical "
            "collisions during that day and hour."
        )

        heatmap_data = pd.DataFrame(
            0,
            index=WEEKDAYS,
            columns=range(24),
        )

        for day in WEEKDAYS:
            day_filters = filters.copy()
            day_filters["weekday"] = [day]

            day_df = pd.DataFrame(
                temporal_trends("hour", day_filters)
            )

            if not day_df.empty:
                for _, row in day_df.iterrows():
                    heatmap_data.loc[day, int(row["hour"])] = (
                        row["collision_count"]
                    )

        fig, ax = plt.subplots(figsize=(12, 4))

        heatmap = ax.imshow(
            heatmap_data,
            cmap="YlOrRd",
            aspect="auto",
        )

        ax.set_xticks(range(24))
        ax.set_xticklabels(range(24))

        ax.set_yticks(range(7))
        ax.set_yticklabels(WEEKDAYS)

        ax.set_xlabel("Hour of the Day")
        ax.set_ylabel("Day of the Week")

        fig.colorbar(
            heatmap,
            ax=ax,
            label="Collision Count",
        )

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    # TAB 4: Collision Severity
    with severity:
        st.header("Collision Severity")

        severity_df = pd.DataFrame(
            severity_distribution(filters)
        )

        if not severity_df.empty:
            st.bar_chart(
                severity_df.set_index("severity")["collision_count"]
            )

            st.subheader("Severity Breakdown")

            st.dataframe(
                severity_df,
                hide_index=True,
            )


def chat_enabled():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--chat", action="store_true")
    arguments, _ = parser.parse_known_args()
    return arguments.chat


if __name__ == "__main__":
    st.set_page_config(
        page_title="SANDAG Traffic Dashboard",
        page_icon="🚗",
        layout="wide",
    )

    if chat_enabled():
        from src.chat import render_chat

        navigation = st.navigation(
            [
                st.Page(
                    render_dashboard,
                    title="Visual Analytics",
                    icon="📊",
                ),
                st.Page(
                    render_chat,
                    title="Chat",
                    icon="💬",
                ),
            ]
        )
        navigation.run()
    else:
        render_dashboard()
