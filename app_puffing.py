import glob
import os
from datetime import datetime, time
import warnings
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

warnings.filterwarnings("ignore")

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="PP Analyzer (Puffing #1 & #2)", layout="wide"
)

st.title("🔥 PP Analyzer (Puffing Log Analysis)")
st.write(
    "Data analysis application for Puffing #1 and Puffing #2 trend logs, integrating Google Colab workflows."
)

# ---------------------------------------------------------
# COLUMN MAPPING DICTIONARIES
# ---------------------------------------------------------
column_mapping_PP1 = {
    'C2003' : 'Feed Rate (Hz) C2003',
    'P2001' : 'CB Current (AMP) P2001',
    'C2006': 'FRV Current (AMP) C2006',
    'C2007': 'BRV Current (AMP) C2007',

    'TT2410': 'FRV Inlet Steam Temp (F) TT2410',
    # Make Up Steam
    'FT2000': 'Make Up Steam Flow Rate (LBs/HR) FT2000',
    'PCV2000': 'Make Up Steam Control (%) PCV2000',
    'PIC2000': 'Make Up Steam Pressure (PSI) PIC2000',
    'PD2302': 'Strainer Differential Pressure (mmH20) PD2302',

    'FT2402': 'Main System Steam Velocity (FT/SEC) FT2402',
    'PT2000': 'Main System Steam Pressure (PSI) PT2000',
    'TIC2000': 'Main System Steam Control Temp (F) TIC200',
    'TT2000': 'Main System Steam Temp (F) TT2000',
    'TT2402': 'Pre-Heater Temp (F) TT2402',

    # Souper Heater
    'TT2413': 'S.H. Inlet Temp (F) TT2413',
    'TIC2403': 'S.H. Outlet Control Temp (F) TIC2403',
    'TT2403': 'S.H. Outlet Temp (F) TT2403',
    'TT2423': 'S.H. Combustion Temp (F) TT2423',
    'TCV2403' : 'S.H. Control Output (%) TCV2403',
    'PT2403' : 'S.H Fuel Gas Feed Pressure (PSI) PT2403',
    'FT2506': 'ByPass Steam Flowrate (LBs/Hr) FT2506', 
    'FT2403': 'Bypass Before S.H. Steam Flowrate (LBs/Hr) FT2403',
    'TT2412' : 'Inlet temp for Cyclon (F) TT2412',
    
    # Cooler 
    'TT2406': 'Cooler Outlet Temp (F) TT2406',
    'TT2416': 'Cooler Inlet Temp (F) TT2416',
    'TT2404': 'Cooler Inlet Cylclon Air Temp (F) TT2404',
    'TT2405': 'Puffed Soy Transfer Air Temp (F) TT2405',
    # Seal Water
    'PT2103': 'CB Seal Water Pressure (PSI) PT2103',
    'FT2103': 'CB Seal Water Flow Rate Driven Side (GPM) FT2103',
    'FT2113': 'CB Seal Water Flow Rate Non-Driven Side (GPM) FT2113',
    'TT1_2006': 'CB Seal Water Temp Driven Side (F)? TT1_2006',
    'TT2_2006': 'CB Seal Water Temp Non-Driven Side (F)? TT1_2006',
    'TT3_2006': 'CB Bearling Cooling Water Temp (F)? TT1_2006',

    'FT2101': 'CB Bearling Cooling Water Flow Rate (GPM) FT2101',

    'PT2205': 'CB Seal Water Back Up Tank Air Pressure (PSI) PT2205',
}

column_mapping_PP2 = {
    'EM2152': 'CB Current (AMP) EM2152',
    'EM25560.': 'FRV Current (AMP) EM25560.',
    'EM25570': 'BRV Current (AMP) EM25570',
    
    # Make Up Steam
    'FT20530': 'Make Up Steam Flow Rate (LBs/HR) FT20530',
    'DPT2357': 'Strainer Differential Pressure DPT2357',

    # Main System Steam
    'PT20510': 'Main System Pressure (PSI) PT20510',
    'PT2051.Out': 'Main System Pressure PID Control (%) PT2051.Out',
    'PT2051.PV': 'Main System Pressure PV (PSI) PT2051.PV',
    'PT2051.SP': 'Main System Pressure SP (PSI) PT2051.SP',

    'FT24540': 'Main System Steam Velocity FT24540',

    'TT2051.out': 'Main System Temp Control (%) TT2051.out',
    'TT2051.PV': 'Main System Temp PV (F) TT2051.PV',
    'TT2051.SP': 'Main System Temp SP (F) TT2051.SP',

    # Super Heater
    'TT2454O.Out': 'S.H. Outlet Control (%) TT2454O.Out',
    'TT2454O.PV': 'S.H. Outlet Temp PV (F) TT2454O.PV',
    'TT2454O.SP': 'S.H. Outlet Temp SP (F) TT2454O.SP',
    'TEMP_TE2454O0': 'S.H. Outlet Temp (F) TEMP_TE2454O0',
    'TEMP_TE2454I': 'S.H. Inlet Temp (F) TEMP_TE2454I',

    'TE20510.': 'Inlet Temp for Cyclone (F) TE20510.',

    # Cooler
    'TEMP_TE2455I0': 'Cooler Inlet Temp (F) TEMP_TE2455I0',
    'TEMP_TE2455O0': 'Cooler Outlet Temp (F) TEMP_TE2455O0',

    # Seal Water
    'PT2152.0': 'CB Seal Water Pressure (PSI) PT2152.0',
    '.[Puffing2.Flow_Rate_FP6.]': 'CB Seal Water Flow Rate Driven Side (GPM) .[Puffing2.Flow_Rate_FP6.]',
    '.[Puffing2.Flow_Rate_FP7.]': 'CB Seal Water Flow Rate Non-Driven Side (GPM) .[Puffing2.Flow_Rate_FP7.]',
    '.[Puffing2.FLOW_RATE_FP8.]': 'CB Bearing Cooling Water Flow Rate (GPM) .[Puffing2.FLOW_RATE_FP8.]',
}

# ---------------------------------------------------------
# EVENT DEFINITIONS
# ---------------------------------------------------------
event_dates_for_PP1 = {
    "2025-08-11 05:00:00": "Exchange <br> Make up <br> Steam meter",
    "2025-08-18 05:00:00": "Exchange <br> Main Flow meter",
    "2025-08-25 22:00:00": "Stack",
    "2025-08-30 01:00:00": "Stack",
    "2025-08-30 08:30:00": "Stack",
    "2025-09-07 22:00:00": "Stack",
    "2025-09-08 10:00:00": "Bypass opening rate 45%",
    "2025-09-09 12:00:00": "Stack",
    "2025-09-10 12:00:00": "FRV交換",
    "2026-01-19 12:00:00": "GearBox Changed",
    "2026-07-03 12:30:00": "temporary power outage",
    "2026-07-03 12:00:00": "CB Broken and Exchange new one",
    "2026-07-09 16:00:00": "CB Bearing Water Line Solenoid Valve Change",
    "2026-08-08 10:40:00": "Seal Water Preassure Low",
    "2026-10-06 8:00:00": "Power Surge happen <br> CB Broken and Change the blower",
    "2026-11-18 18:00:00": "FRV交換",
}

event_dates_for_PP2 = {
    '2025-11-14 08:00:00': "PP2 Bug <br> Filtter <br> Issue and Solved ",
    '2025-11-11 08:00:00': "Something <br> Wrong <BR> With Pressure",
    '2026-02-01 08:00:00': "PP2 Puffing Exhaust <br> Something Wrong",
    '2026-02-18 07:00:00': "PP2 GearBox Changed <br> PP2 Mechanical Seal <br> Replacements <br> Super Heater <br> PM Conducted",
    '2026-03-19 13:00:00': "PP2 Changed BRV",
    '2026-03-31 14:00:00': "PP2 Make UP Steam Control Fix",
    '2026-04-27 07:00:00': "PP2 Changed BRV <br> Due to High Current of BRV",
    '2026-07-03 12:30:00': "temporary power outage",
    '2026-07-08 16:00:00': "Start to process soy",
    '2026-07-17 08:00:00': "Seal Water Pump Exchange",
    '2026-07-17 13:00:00': "Seal Water Pressure Sensore Exchange",
}

# ---------------------------------------------------------
# DATA PROCESSING HELPER FUNCTIONS
# ---------------------------------------------------------

def process_dataframe(df, column_mapping):
    """Clean, rename, parse timestamp, and numeric-convert the given DataFrame."""
    if df.empty:
        return df

    df = df.copy()

    # TimeStamp Parsing
    if "TimeStamp" in df.columns:
        df["TimeStamp"] = pd.to_datetime(
            df["TimeStamp"], errors="coerce", format="mixed"
        )
        df.dropna(subset=["TimeStamp"], inplace=True)

    # Column Renaming Logic
    rename_dict = {}
    for old_col in df.columns:
        for key, value in column_mapping.items():
            if key in old_col:
                rename_dict[old_col] = value
                break
    df.rename(columns=rename_dict, inplace=True)
    df = df.loc[:, ~df.columns.duplicated()]

    if "TimeStamp" in df.columns:
        df.drop_duplicates(subset=["TimeStamp"], inplace=True)
        df.sort_values("TimeStamp", inplace=True)

    df.replace("Null", 0, inplace=True)

    # Numeric conversion
    for col in df.columns:
        if col != "TimeStamp":
            try:
                df[col] = pd.to_numeric(df[col])
            except (TypeError, ValueError):
                continue

    return df.reset_index(drop=True)


def add_event_history_annotations(fig, plot_data, event_dates):
    """Add red dashed vertical lines and event annotations across all subplots."""
    if plot_data.empty or "TimeStamp" not in plot_data.columns:
        return

    min_plot_date = plot_data["TimeStamp"].min()
    max_plot_date = plot_data["TimeStamp"].max()

    for date_str, text in event_dates.items():
        event_date = pd.to_datetime(date_str)
        if min_plot_date <= event_date <= max_plot_date:
            fig.add_vline(
                x=event_date,
                line_width=1.5,
                line_dash="dash",
                line_color="red",
            )
            fig.add_annotation(
                x=event_date,
                y=1,
                xref="x",
                yref="paper",
                text=text,
                showarrow=False,
                yshift=10,
                font=dict(size=10, color="red"),
            )

def add_highlight_ranges(fig, plot_data, highlight_ranges):
    """Add semi-transparent vertical highlight bands (vrect) across all subplots."""
    if plot_data.empty or "TimeStamp" not in plot_data.columns or not highlight_ranges:
        return

    min_plot_date = plot_data["TimeStamp"].min()
    max_plot_date = plot_data["TimeStamp"].max()

    for hr in highlight_ranges:
        h_start = hr["start"]
        h_end = hr["end"]
        if h_end <= h_start:
            continue
        # Only draw if the highlight range overlaps with the displayed date range
        if h_end < min_plot_date or h_start > max_plot_date:
            continue

        clamped_start = max(h_start, min_plot_date)
        clamped_end = min(h_end, max_plot_date)

        fig.add_vrect(
            x0=clamped_start,
            x1=clamped_end,
            fillcolor=hr["color"],
            opacity=hr["opacity"],
            layer="below",
            line_width=0,
        )

        if hr.get("label"):
            midpoint = clamped_start + (clamped_end - clamped_start) / 2
            fig.add_annotation(
                x=midpoint,
                y=1,
                xref="x",
                yref="paper",
                text=hr["label"],
                showarrow=False,
                yshift=22,
                font=dict(size=11, color="#333333"),
                bgcolor=hr["color"],
                opacity=0.85,
            )



def get_event_dataframe(event_dates_dict):
    """Convert event dates dictionary into a clean Pandas DataFrame for table display."""
    events_list = []
    for date_str, desc in event_dates_dict.items():
        clean_desc = (
            desc.replace("<br>", " ").replace("<BR>", " ").replace("  ", " ")
        )
        events_list.append(
            {
                "Event Date & Time": pd.to_datetime(date_str),
                "Event Description": clean_desc,
            }
        )
    df_events = pd.DataFrame(events_list)
    if not df_events.empty:
        df_events = df_events.sort_values(
            "Event Date & Time"
        ).reset_index(drop=True)
    return df_events


# ---------------------------------------------------------
# SIDEBAR - DATA LOADING LOGIC
# ---------------------------------------------------------
st.sidebar.header("📁 Data Loading")

puffing_target = st.sidebar.radio(
    "Select Target Puffing Unit:", ["Puffing #1", "Puffing #2"]
)

uploaded_files = st.sidebar.file_uploader(
    f"Upload CSV files for {puffing_target} (Optional)",
    type=["csv"],
    accept_multiple_files=True,
)

raw_data = pd.DataFrame()

# 1. Uploaded files take priority
if uploaded_files:
    st.sidebar.success(f"Using uploaded CSV file(s) for {puffing_target}.")
    for file in uploaded_files:
        tmp = pd.read_csv(file, low_memory=False)
        raw_data = pd.concat([raw_data, tmp], axis=0)

# 2. Auto-load from GitHub Repository
else:
    if puffing_target == "Puffing #1":
        search_dir = "data/Puffing#1"
        fallback_dirs = ["data/PP/PP1", "PP1"]
    else:
        search_dir = "data/Puffing#2"
        fallback_dirs = ["data/PP/PP2", "PP2"]

    search_paths = []
    
    if os.path.exists(search_dir):
        for fname in os.listdir(search_dir):
            if fname.endswith(".csv"):
                search_paths.append(os.path.join(search_dir, fname))
                
    for fb in fallback_dirs:
        if os.path.exists(fb):
            for fname in os.listdir(fb):
                if fname.endswith(".csv"):
                    search_paths.append(os.path.join(fb, fname))

    search_paths = sorted(list(set(search_paths)))

    if search_paths:
        st.sidebar.info(
            f"Automatically concatenated {len(search_paths)} CSV file(s) for {puffing_target} from repo."
        )
        for path in search_paths:
            tmp = pd.read_csv(path, low_memory=False)
            raw_data = pd.concat([raw_data, tmp], axis=0)
    else:
        st.info(
            f"👈 Please upload CSV file(s) or add files into `data/Puffing#1/` or `data/Puffing#2/` in your repository."
        )

# ---------------------------------------------------------
# MAIN ANALYSIS & PLOTTING
# ---------------------------------------------------------
if not raw_data.empty:
    if puffing_target == "Puffing #1":
        mapping = column_mapping_PP1
        event_dates = event_dates_for_PP1
    else:
        mapping = column_mapping_PP2
        event_dates = event_dates_for_PP2

    data = process_dataframe(raw_data, mapping)

    st.markdown("---")

    # Export Data Option in Sidebar
    st.sidebar.markdown("---")
    st.sidebar.subheader("💾 Export Processed Data")
    csv_bytes = data.to_csv(index=False).encode("utf-8")
    st.sidebar.download_button(
        label=f"📥 Download Processed {puffing_target} CSV",
        data=csv_bytes,
        file_name=f"{puffing_target.replace(' #', '')}_processed_data.csv",
        mime="text/csv",
    )

    # Date Range Selector & Event Visibility Toggle
    min_dt = data["TimeStamp"].min()
    max_dt = data["TimeStamp"].max()

    st.subheader("📅 Date & Options Filter")
    col_d1, col_t1, col_d2, col_t2 = st.columns(4)
    start_date = col_d1.date_input("Start Date", min_dt.date())
    start_time = col_t1.time_input("Start Time", time(0, 0))
    end_date = col_d2.date_input("End Date", max_dt.date())
    end_time = col_t2.time_input("End Time", time(23, 59))

    # ★ イベントログ（縦の赤線）表示切替チェックボックス & ハイライト設定
    col_chk1, col_chk2 = st.columns(2)
    show_events = col_chk1.checkbox("🚩 Show Maintenance/Event Annotations on Charts", value=True)
    enable_highlight = col_chk2.checkbox("🎨 Highlight Specific Date/Time Ranges", value=False)

    highlight_ranges = []
    if enable_highlight:
        with st.expander("🎨 Highlight Range Settings", expanded=True):
            col_h_cfg1, col_h_cfg2 = st.columns([1, 2])
            num_highlights = col_h_cfg1.number_input(
                "Number of Highlight Ranges:",
                min_value=1,
                max_value=10,
                value=1,
                step=1,
                key="num_highlights",
            )
            highlight_opacity = col_h_cfg2.slider(
                "Highlight Opacity (濃さ):",
                min_value=0.05,
                max_value=0.50,
                value=0.20,
                step=0.05,
                key="highlight_opacity",
            )

            default_colors = [
                "#FFD700",  # Gold / Yellow
                "#87CEEB",  # Sky Blue
                "#90EE90",  # Light Green
                "#FFB6C1",  # Light Pink
                "#DDA0DD",  # Plum / Purple
                "#FFA07A",  # Light Salmon
            ]

            for i in range(int(num_highlights)):
                st.markdown(f"**Highlight Range #{i + 1}**")
                c1, c2, c3, c4, c5, c6 = st.columns([1.2, 1, 1.2, 1, 0.7, 1.5])
                h_start_date = c1.date_input(
                    "Start Date",
                    start_date,
                    key=f"h_start_date_{i}",
                )
                h_start_time = c2.time_input(
                    "Start Time",
                    time(0, 0),
                    key=f"h_start_time_{i}",
                )
                h_end_date = c3.date_input(
                    "End Date",
                    start_date,
                    key=f"h_end_date_{i}",
                )
                h_end_time = c4.time_input(
                    "End Time",
                    time(23, 59),
                    key=f"h_end_time_{i}",
                )
                h_color = c5.color_picker(
                    "Color",
                    default_colors[i % len(default_colors)],
                    key=f"h_color_{i}",
                )
                h_label = c6.text_input(
                    "Label (Optional)",
                    value="",
                    placeholder="e.g. Test Run",
                    key=f"h_label_{i}",
                )

                h_start_dt = pd.to_datetime(f"{h_start_date} {h_start_time}")
                h_end_dt = pd.to_datetime(f"{h_end_date} {h_end_time}")

                if h_end_dt <= h_start_dt:
                    st.warning(f"Highlight Range #{i + 1}: End Date/Time must be after Start Date/Time.")
                else:
                    highlight_ranges.append(
                        {
                            "start": h_start_dt,
                            "end": h_end_dt,
                            "color": h_color,
                            "opacity": highlight_opacity,
                            "label": h_label.strip(),
                        }
                    )

    start_dt = pd.to_datetime(f"{start_date} {start_time}")
    end_dt = pd.to_datetime(f"{end_date} {end_time}")

    plot_data = data[
        (data["TimeStamp"] >= start_dt) & (data["TimeStamp"] <= end_dt)
    ]

    if plot_data.empty:
        st.warning("No data available in the selected date range.")
    else:
        # Navigation Tabs
        tab1, tab_ma, tab2, tab_scatter, tab3, tab4 = st.tabs(
            [
                "📈 Multi-Graph Trend",
                "📊 Multi-Graph (Moving Avg)",
                "🔀 Overlaid Multi-Tag",
                "🔵 Scatter Plot",
                "📅 Maintenance & Event Logs",
                "📋 Raw Data Table",
            ]
        )

        available_tags = [
            col for col in plot_data.columns if col != "TimeStamp"
        ]

        # --- TAB 1: Multi-Graph Subplots (複数グラフ縦並び) ---
        with tab1:
            st.subheader(f"Multi-Graph Trend Analysis ({puffing_target})")

            selected_tags = st.multiselect(
                "Select Tags to Plot (Each gets its own synchronized graph):",
                available_tags,
                default=[],
            )

            include_feed_rate = st.checkbox(
                "Overlay Feed Rate on all graphs (if available)", value=False
            )

            if not selected_tags:
                st.warning("Please select at least one tag to display.")
            else:
                num_tags = len(selected_tags)

                fig1 = make_subplots(
                    rows=num_tags,
                    cols=1,
                    shared_xaxes=True,
                    vertical_spacing=0.08 / max(1, num_tags - 1) if num_tags > 1 else 0.05,
                    subplot_titles=[f"Tag: {t}" for t in selected_tags],
                )

                feed_col = [c for c in plot_data.columns if "Feed Rate" in c]

                for idx, tag in enumerate(selected_tags, start=1):
                    fig1.add_trace(
                        go.Scatter(
                            x=plot_data["TimeStamp"],
                            y=plot_data[tag],
                            mode="lines",
                            name=tag,
                        ),
                        row=idx,
                        col=1,
                    )

                    if include_feed_rate and feed_col:
                        fig1.add_trace(
                            go.Scatter(
                                x=plot_data["TimeStamp"],
                                y=plot_data[feed_col[0]],
                                mode="lines",
                                name="Feed Rate",
                                line=dict(dash="dot", color="gray"),
                                opacity=0.6,
                            ),
                            row=idx,
                            col=1,
                        )

                fig1.update_layout(
                    height=max(400, 300 * num_tags),
                    title_text=f"{puffing_target} - Individual Trends (Synchronized X-Axis)",
                    showlegend=False,
                    xaxis_type="date",
                )

                # ★ チェックボックスがONの場合のみイベントアノテーションを追加
                if show_events:
                    add_event_history_annotations(fig1, plot_data, event_dates)

                if highlight_ranges:
                    add_highlight_ranges(fig1, plot_data, highlight_ranges)

                st.plotly_chart(fig1, use_container_width=True)

        # --- NEW TAB: Multi-Graph Moving Average (移動平均グラフ) ---
        with tab_ma:
            st.subheader(f"Multi-Graph Moving Average Analysis ({puffing_target})")

            col_ma1, col_ma2 = st.columns([1, 2])
            with col_ma1:
                ma_hours = st.number_input(
                    "Moving Average Window (Hours):",
                    min_value=0.1,
                    max_value=720.0,
                    value=6.0,
                    step=0.5,
                    help="移動平均をとる時間幅を入力してください（例: 0.5 = 30分, 24 = 1日）",
                    key="ma_window_hours",
                )
            with col_ma2:
                selected_tags_ma = st.multiselect(
                    "Select Tags to Plot (Moving Average):",
                    available_tags,
                    default=[],
                    key="selected_tags_ma",
                )

            col_opt1, col_opt2 = st.columns(2)
            show_raw_bg = col_opt1.checkbox(
                "Show Raw Data in Background", value=True, key="ma_show_raw"
            )
            include_feed_rate_ma = col_opt2.checkbox(
                "Overlay Feed Rate Moving Avg (if available)",
                value=False,
                key="ma_feed_rate",
            )

            if not selected_tags_ma:
                st.warning("Please select at least one tag to display.")
            else:
                # 時間幅を分単位の文字列に変換（小数入力にも対応するため）
                window_mins = max(1, int(round(ma_hours * 60)))
                window_str = f"{window_mins}min"

                # TimeStampをインデックスにして移動平均を計算
                ma_df = plot_data.set_index("TimeStamp")
                num_tags_ma = len(selected_tags_ma)

                fig_ma = make_subplots(
                    rows=num_tags_ma,
                    cols=1,
                    shared_xaxes=True,
                    vertical_spacing=0.08 / max(1, num_tags_ma - 1) if num_tags_ma > 1 else 0.05,
                    subplot_titles=[f"Tag: {t} ({ma_hours}h Moving Avg)" for t in selected_tags_ma],
                )

                feed_col = [c for c in plot_data.columns if "Feed Rate" in c]

                for idx, tag in enumerate(selected_tags_ma, start=1):
                    # 生データを背景に薄く表示（チェックボックスON時）
                    if show_raw_bg:
                        fig_ma.add_trace(
                            go.Scatter(
                                x=ma_df.index,
                                y=ma_df[tag],
                                mode="lines",
                                name=f"{tag} (Raw)",
                                line=dict(color="lightgray", width=1),
                                opacity=0.5,
                            ),
                            row=idx,
                            col=1,
                        )

                    # 移動平均を計算してプロット
                    ma_series = ma_df[tag].rolling(window=window_str, min_periods=1).mean()
                    fig_ma.add_trace(
                        go.Scatter(
                            x=ma_series.index,
                            y=ma_series,
                            mode="lines",
                            name=f"{tag} ({ma_hours}h MA)",
                            line=dict(width=2.5),
                        ),
                        row=idx,
                        col=1,
                    )

                    # Feed Rateの移動平均を重ね合わせ（チェックボックスON時）
                    if include_feed_rate_ma and feed_col:
                        feed_ma = ma_df[feed_col[0]].rolling(window=window_str, min_periods=1).mean()
                        fig_ma.add_trace(
                            go.Scatter(
                                x=feed_ma.index,
                                y=feed_ma,
                                mode="lines",
                                name=f"Feed Rate ({ma_hours}h MA)",
                                line=dict(dash="dot", color="gray"),
                                opacity=0.7,
                            ),
                            row=idx,
                            col=1,
                        )

                fig_ma.update_layout(
                    height=max(400, 300 * num_tags_ma),
                    title_text=f"{puffing_target} - {ma_hours}h Moving Average Trends (Synchronized X-Axis)",
                    showlegend=False,
                    xaxis_type="date",
                )

                # イベントアノテーションの表示
                if show_events:
                    add_event_history_annotations(fig_ma, plot_data, event_dates)

                if highlight_ranges:
                    add_highlight_ranges(fig_ma, plot_data, highlight_ranges)

                st.plotly_chart(fig_ma, use_container_width=True)

        # --- TAB 2: Multi-Tag Comparison (左右2軸で複数重ね合わせ) ---
        with tab2:
            st.subheader(f"Overlaid Multi-Variable Comparison ({puffing_target})")

            col_tag1, col_tag2 = st.columns(2)
            tags_left = col_tag1.multiselect(
                "Select Left Y-Axis Tags:",
                available_tags,
                default=[available_tags[0]] if available_tags else [],
                key="tags_left",
            )
            tags_right = col_tag2.multiselect(
                "Select Right Y-Axis Tags:",
                available_tags,
                default=[available_tags[1]] if len(available_tags) > 1 else [],
                key="tags_right",
            )

            use_sec_y = len(tags_right) > 0

            fig2 = make_subplots(specs=[[{"secondary_y": use_sec_y}]])

            # 左Y軸
            for t_left in tags_left:
                fig2.add_trace(
                    go.Scatter(
                        x=plot_data["TimeStamp"],
                        y=plot_data[t_left],
                        mode="lines",
                        name=f"[L] {t_left}",
                    ),
                    secondary_y=False,
                )

            # 右Y軸
            for t_right in tags_right:
                fig2.add_trace(
                    go.Scatter(
                        x=plot_data["TimeStamp"],
                        y=plot_data[t_right],
                        mode="lines",
                        name=f"[R] {t_right}",
                    ),
                    secondary_y=True,
                )

            fig2.update_layout(
                title=dict(
                    text=f"{puffing_target} - Overlaid Comparison Plot",
                    x=0.5,
                ),
                xaxis_title="Time",
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.15,
                    xanchor="center",
                    x=0.5,
                ),
                height=650,
            )

            # ★ チェックボックスがONの場合のみイベントアノテーションを追加
            if show_events:
                add_event_history_annotations(fig2, plot_data, event_dates)

            if highlight_ranges:
                add_highlight_ranges(fig2, plot_data, highlight_ranges)

            st.plotly_chart(fig2, use_container_width=True)

        # --- NEW TAB: Scatter Plot (散布図・ハイライト期間ごとの色分け対応) ---
        with tab_scatter:
            st.subheader(f"Scatter Plot Analysis ({puffing_target})")

            col_sc1, col_sc2 = st.columns(2)
            x_tag = col_sc1.selectbox(
                "Select X-Axis Tag:",
                available_tags,
                index=None,
                placeholder="Choose X-Axis tag...",
                key="scatter_x_tag",
            )
            y_tag = col_sc2.selectbox(
                "Select Y-Axis Tag:",
                available_tags,
                index=None,
                placeholder="Choose Y-Axis tag...",
                key="scatter_y_tag",
            )

            col_sc_opt1, col_sc_opt2, col_sc_opt3, col_sc_opt4 = st.columns([1.2, 1.2, 1, 1])
            show_other_points = col_sc_opt1.checkbox(
                "Show Points Outside Highlights",
                value=True,
                key="scatter_show_other",
            )
            show_trendline = col_sc_opt2.checkbox(
                "Show Linear Trendline",
                value=False,
                key="scatter_trendline",
            )
            marker_size = col_sc_opt3.slider(
                "Marker Size:",
                min_value=2,
                max_value=14,
                value=6,
                step=1,
                key="scatter_marker_size",
            )
            marker_opacity = col_sc_opt4.slider(
                "Marker Opacity:",
                min_value=0.1,
                max_value=1.0,
                value=0.7,
                step=0.05,
                key="scatter_marker_opacity",
            )

            if not x_tag or not y_tag:
                st.warning("Please select both X-Axis and Y-Axis tags to display the scatter plot.")
            else:
                scatter_df = plot_data[["TimeStamp", x_tag, y_tag]].dropna()

                if scatter_df.empty:
                    st.warning("No valid numeric data available for the selected tags.")
                else:
                    fig_sc = go.Figure()
                    stats_rows = []

                    def _add_scatter_group(df_grp, name, color, opacity_val, is_background=False):
                        if df_grp.empty:
                            return
                        fig_sc.add_trace(
                            go.Scatter(
                                x=df_grp[x_tag],
                                y=df_grp[y_tag],
                                mode="markers",
                                name=name,
                                marker=dict(
                                    color=color,
                                    size=marker_size if not is_background else max(2, marker_size - 1),
                                    opacity=opacity_val,
                                ),
                                customdata=df_grp["TimeStamp"].dt.strftime("%Y-%m-%d %H:%M:%S"),
                                hovertemplate=(
                                    f"<b>{name}</b><br>"
                                    "Time: %{customdata}<br>"
                                    f"{x_tag}: %{{x:.3f}}<br>"
                                    f"{y_tag}: %{{y:.3f}}<extra></extra>"
                                ),
                            )
                        )

                        # Calculate summary stats
                        corr_val = df_grp[x_tag].corr(df_grp[y_tag]) if len(df_grp) >= 2 else np.nan
                        stats_rows.append(
                            {
                                "Group": name,
                                "Points": len(df_grp),
                                f"X Mean ({x_tag})": round(df_grp[x_tag].mean(), 3),
                                f"Y Mean ({y_tag})": round(df_grp[y_tag].mean(), 3),
                                "Correlation (r)": round(corr_val, 4) if pd.notna(corr_val) else None,
                            }
                        )

                        # Optional linear trendline
                        if show_trendline and len(df_grp) >= 2 and df_grp[x_tag].nunique() >= 2:
                            try:
                                slope, intercept = np.polyfit(df_grp[x_tag], df_grp[y_tag], 1)
                                x_line = np.array([df_grp[x_tag].min(), df_grp[x_tag].max()])
                                y_line = slope * x_line + intercept
                                fig_sc.add_trace(
                                    go.Scatter(
                                        x=x_line,
                                        y=y_line,
                                        mode="lines",
                                        name=f"{name} (Trend)",
                                        line=dict(color=color, width=2, dash="dash"),
                                        showlegend=True,
                                    )
                                )
                            except Exception:
                                pass

                    if highlight_ranges:
                        # Identify points belonging to any highlight range
                        any_highlight_mask = pd.Series(False, index=scatter_df.index)
                        group_masks = []

                        for i, hr in enumerate(highlight_ranges):
                            mask = (scatter_df["TimeStamp"] >= hr["start"]) & (
                                scatter_df["TimeStamp"] <= hr["end"]
                            )
                            any_highlight_mask |= mask
                            label_text = (
                                hr["label"]
                                if hr.get("label")
                                else f"Highlight #{i + 1} ({hr['start'].strftime('%m/%d %H:%M')} - {hr['end'].strftime('%m/%d %H:%M')})"
                            )
                            group_masks.append((mask, label_text, hr["color"]))

                        # 1. Plot unhighlighted background points first
                        if show_other_points:
                            other_df = scatter_df[~any_highlight_mask]
                            _add_scatter_group(
                                other_df,
                                "Other (Outside Highlights)",
                                "#B0B0B0",
                                max(0.15, marker_opacity * 0.45),
                                is_background=True,
                            )

                        # 2. Plot each highlight range with its selected color
                        for mask, label_text, color in group_masks:
                            sub_df = scatter_df[mask]
                            _add_scatter_group(sub_df, label_text, color, marker_opacity)
                    else:
                        st.info(
                            "💡 Turn on **🎨 Highlight Specific Date/Time Ranges** above to color-code points by specific time periods."
                        )
                        _add_scatter_group(scatter_df, "All Data", "#1f77b4", marker_opacity)

                    fig_sc.update_layout(
                        title=dict(
                            text=f"{puffing_target} - Scatter Plot: {x_tag} vs {y_tag}",
                            x=0.5,
                        ),
                        xaxis_title=x_tag,
                        yaxis_title=y_tag,
                        height=650,
                        legend=dict(
                            orientation="h",
                            yanchor="top",
                            y=-0.15,
                            xanchor="center",
                            x=0.5,
                        ),
                    )

                    st.plotly_chart(fig_sc, use_container_width=True)

                    if stats_rows:
                        st.markdown("**📊 Group Summary Statistics**")
                        st.dataframe(pd.DataFrame(stats_rows), use_container_width=True)

        # --- TAB 3: Maintenance & Event Logs ---
        with tab3:
            st.subheader(f"📅 Registered Event History ({puffing_target})")
            st.write(
                "List of maintenance events, equipment exchanges, and operational issues for the selected unit."
            )

            df_events = get_event_dataframe(event_dates)

            if not df_events.empty:
                filtered_events = df_events[
                    (df_events["Event Date & Time"] >= start_dt)
                    & (df_events["Event Date & Time"] <= end_dt)
                ]

                st.markdown(
                    f"**Events within selected Date Filter ({start_dt.strftime('%Y-%m-%d')} to {end_dt.strftime('%Y-%m-%d')}):**"
                )
                if not filtered_events.empty:
                    st.dataframe(filtered_events, use_container_width=True)
                else:
                    st.info(
                        "No registered events fall within the current date filter range."
                    )

                st.markdown("---")
                st.markdown(
                    f"**All Registered Events for {puffing_target}:**"
                )
                st.dataframe(df_events, use_container_width=True)
            else:
                st.info(f"No events registered for {puffing_target}.")

        # --- TAB 4: Raw Data Table ---
        with tab4:
            st.subheader("📋 Processed Data Table")
            st.dataframe(plot_data, use_container_width=True)
