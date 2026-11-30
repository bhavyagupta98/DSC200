
import argparse

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import pydeck as pdk

from src.analytics import (
    aggregate_collisions,
    filter_options,
    dashboard_hotspots,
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
        "weather",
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

    st.sidebar.subheader("Weather Conditions")

    selected_weather = st.sidebar.selectbox(
        "Select weather condition",
        options=["All Conditions"] + options["weather"],
        key="weather",
    )

    # Build filters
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

    if selected_weather != "All Conditions":
        filters["weather"] = [selected_weather]

    # Validate selected filters
    if not filters["highway_type"]:
        st.warning("Please select at least one road type.")
        st.stop()

    summary = summary_statistics(filters)

    if summary["total_collisions"] == 0:
        st.warning(
            "There are no documented collisions with this set of filters. "
            "Please select a different combination in the sidebar."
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
    hotspots, overview, trends, severity, weather = st.tabs([
        "Geographic Hotspots",
        "Overview",
        "Temporal Trends",
        "Collision Severity",
        "Weather Analysis",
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
            f"{year_range[0]}–{year_range[1]} · "
            f"{selected_weather}"
        )

        # Increase geographic precision for individual cities
        grid_size = (
            0.01 if selected_region == "All Cities" else 0.002
        )

        # Dashboard-specific hotspot analysis
        hotspot_df = pd.DataFrame(
            dashboard_hotspots(
                filters=hotspot_filters,
                grid_size=grid_size,
                limit=100,
            )
        )

        if not hotspot_df.empty:

            # Use average actual collision coordinates
            map_df = hotspot_df.rename(
                columns={
                    "latitude": "lat",
                    "longitude": "lon",
                }
            ).copy()

            # Calculate marker radius in Python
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

            # Interactive map with road names and hover tooltips
            deck = pdk.Deck(
                layers=[layer],
                initial_view_state=view,
                map_style=(
                    "https://basemaps.cartocdn.com/gl/"
                    "positron-gl-style/style.json"
                ),
                tooltip={
                    "text": (
                        "Primary Road: {primary_road}\n"
                        "Secondary Road: {secondary_road}\n"
                        "Area Collisions: {collision_count}\n"
                        "Area Fatalities: {total_fatalities}\n"
                        "Area Injuries: {total_injuries}"
                    )
                },
            )

            st.pydeck_chart(
                deck,
                use_container_width=True,
                height=500,
            )

            st.caption(
                "Hover over a marker to view representative road names, "
                "collision counts, fatalities, and injuries. "
                "Larger markers represent more collisions."
            )

            st.subheader("Top 10 Collision Hotspots")

            top_hotspots = hotspot_df.head(10).copy()

            top_hotspots.insert(
                0,
                "Rank",
                range(1, len(top_hotspots) + 1),
            )

            top_hotspots = top_hotspots.rename(columns={
                "primary_road": "Primary Road",
                "secondary_road": "Secondary Road",
                "collision_count": "Collisions",
                "total_fatalities": "Fatalities",
                "total_injuries": "Injuries",
            })

            top_hotspots = top_hotspots[
                [
                    "Rank",
                    "Primary Road",
                    "Secondary Road",
                    "Collisions",
                    "Fatalities",
                    "Injuries",
                ]
            ]

            st.dataframe(
                top_hotspots,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Collisions": st.column_config.NumberColumn(
                        format="localized"
                    ),
                    "Fatalities": st.column_config.NumberColumn(
                        format="localized"
                    ),
                    "Injuries": st.column_config.NumberColumn(
                        format="localized"
                    ),
                },
            )

            st.caption(
                "Road names represent the most frequently recorded "
                "road pair within each hotspot. Collision, fatality, "
                "and injury counts represent the entire geographic area, "
                "not only the listed roads."
            )

        else:
            st.info(
                "No collision hotspots match the selected filters."
            )

        st.caption(
            "Hotspots represent historical collision counts, "
            "not traffic-adjusted accident risk. "
            "Markers represent average collision coordinates "
            "within each geographic area, not exact collision locations."
        )

    # TAB 2: Overview
    with overview:
        st.header("Collision Trends by Year")

        yearly_df = pd.DataFrame(
            temporal_trends("year", filters)
        )

        if not yearly_df.empty:
            yearly_df = yearly_df.rename(columns={
                "year": "Year",
                "collision_count": "Collisions",
            })

            st.line_chart(
                yearly_df.set_index("Year")["Collisions"]
            )

        else:
            st.info("No yearly data matches the selected filters.")

        st.header("Collision Trends by Month")

        monthly_df = pd.DataFrame(
            temporal_trends("month", filters)
        )

        if not monthly_df.empty:
            monthly_df = monthly_df.rename(columns={
                "month": "Month",
                "collision_count": "Collisions",
            })

            st.bar_chart(
                monthly_df.set_index("Month")["Collisions"]
            )

        else:
            st.info("No monthly data matches the selected filters.")

    # TAB 3: Temporal Trends
    with trends:
        st.header("Collisions by Hour")

        st.write(
            "Hours are displayed in 24-hour format. "
            "0 corresponds to midnight and 23 corresponds to 11 PM."
        )

        hourly_df = pd.DataFrame(
            temporal_trends("hour", filters)
        )

        if not hourly_df.empty:
            hourly_df = hourly_df.rename(columns={
                "hour": "Hour",
                "collision_count": "Collisions",
            })

            st.bar_chart(
                hourly_df.set_index("Hour")["Collisions"]
            )

        else:
            st.info("No hourly data matches the selected filters.")

        st.header("Collisions by Day of the Week")

        weekday_df = pd.DataFrame(
            temporal_trends("weekday", filters)
        )

        if not weekday_df.empty:
            weekday_df = weekday_df.set_index("weekday").reindex(
                WEEKDAYS,
                fill_value=0,
            )

            weekday_df = weekday_df.rename(columns={
                "collision_count": "Collisions",
            })

            weekday_df.index.name = "Day of the Week"

            st.bar_chart(weekday_df["Collisions"])

        else:
            st.info("No weekday data matches the selected filters.")

        # Day-of-week and hour heatmap
        st.header("Collision Heatmap by Day and Hour")

        st.write(
            "The heatmap displays the number of historical "
            "collisions during each day and hour."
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

        st.write(
            "Explore the distribution of collisions "
            "across different severity levels."
        )

        severity_df = pd.DataFrame(
            severity_distribution(filters)
        )

        if not severity_df.empty:
            severity_df = severity_df.rename(columns={
                "severity": "Severity",
                "collision_count": "Collisions",
                "total_fatalities": "Fatalities",
                "total_injuries": "Injuries",
            })

            st.bar_chart(
                severity_df.set_index("Severity")["Collisions"]
            )

            st.subheader("Severity Breakdown")

            st.dataframe(
                severity_df,
                hide_index=True,
                use_container_width=True,
            )

        else:
            st.info("No severity data matches the selected filters.")

    # TAB 5: Weather Analysis
    with weather:
        st.header("Collisions by Weather Condition")

        st.write(
            "Explore historical collision patterns across "
            "different weather conditions."
        )

        weather_df = pd.DataFrame(
            aggregate_collisions("weather", filters)
        )

        if not weather_df.empty:
            weather_df = weather_df.sort_values(
                "collision_count",
                ascending=False,
            )

            weather_df = weather_df.rename(columns={
                "weather": "Weather Condition",
                "collision_count": "Collisions",
                "total_fatalities": "Fatalities",
                "total_injuries": "Injuries",
            })

            st.bar_chart(
                weather_df.set_index("Weather Condition")["Collisions"]
            )

            # Weather casualty charts
            weather_col1, weather_col2 = st.columns(2)

            with weather_col1:
                st.subheader("Fatalities by Weather")

                st.bar_chart(
                    weather_df.set_index(
                        "Weather Condition"
                    )["Fatalities"]
                )

            with weather_col2:
                st.subheader("Injuries by Weather")

                st.bar_chart(
                    weather_df.set_index(
                        "Weather Condition"
                    )["Injuries"]
                )

            st.subheader("Weather Condition Breakdown")

            st.dataframe(
                weather_df,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Collisions": st.column_config.NumberColumn(
                        format="localized"
                    ),
                    "Fatalities": st.column_config.NumberColumn(
                        format="localized"
                    ),
                    "Injuries": st.column_config.NumberColumn(
                        format="localized"
                    ),
                },
            )

        else:
            st.info("No weather data matches the selected filters.")

        st.caption(
            "Collision counts reflect historical observations, "
            "not the probability of a collision under each "
            "weather condition. Weather exposure and traffic "
            "volume are not accounted for."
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
