import streamlit as st
import pandas as pd
from supabase import create_client

# ======================================
# PAGE CONFIG
# ======================================

st.set_page_config(
    page_title="Deep Cut",
    page_icon="🎬",
    layout="wide"
)

# ======================================
# STYLE
# ======================================

st.markdown("""
<style>

.stApp {
    background-color: #fff5f5;
}

.main-header {
    text-align: center;
    padding: 2rem;
    border-radius: 20px;
    background: linear-gradient(135deg, #8b1538, #d6336c);
    color: white;
    margin-bottom: 2rem;
}

.card {
    background: white;
    padding: 1rem;
    border-radius: 12px;
    margin-bottom: 1rem;
    border-left: 6px solid #d6336c;
    box-shadow: 0 2px 6px rgba(0,0,0,.08);
}

.roulette-card {
    background: #fff0f6;
    padding: 1rem;
    border-radius: 12px;
    margin-bottom: .75rem;
    border-left: 6px solid #ff6b9a;
}

</style>
""", unsafe_allow_html=True)

# ======================================
# SUPABASE CONNECTION
# ======================================

supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)

# ======================================
# DATA LOADING
# ======================================

@st.cache_data
def load_data():

    all_studios = []
    offset = 0

    while True:

        batch = (
            supabase.table("studios")
            .select("*")
            .range(offset, offset + 999)
            .execute()
            .data
        )

        if not batch:
            break

        all_studios.extend(batch)
        offset += 1000

    studios = pd.DataFrame(all_studios)

    shows = pd.DataFrame(
        supabase.table("demo_shows")
        .select("*")
        .execute()
        .data
    )

    tags = pd.DataFrame(
        supabase.table("tags")
        .select("*")
        .execute()
        .data
    )

    show_tags = pd.DataFrame(
        supabase.table("show_tags")
        .select("*")
        .execute()
        .data
    )

    return shows, studios, tags, show_tags


shows, studios, tags, show_tags = load_data()

# ======================================
# JOINS
# ======================================
tag_lookup = show_tags.merge(
    tags,
    on="tag_id",
    how="inner"
)

# ======================================
# HEADER
# ======================================

st.markdown("""
<div class="main-header">

<h1>˚｡⋆༘🎞️°˖✧˙ Deep Cut ˙✧˖°🎞️ ༘ ⋆｡˚</h1>

<p><strong>Keep Your Interests Fed.</strong></p>

<p>
Discover overlooked television, forgotten classics,
niche OVAs, independent productions, and hidden favorites.
</p>

</div>
""", unsafe_allow_html=True)

# ======================================
# SIDEBAR NAVIGATION
# ======================================

st.sidebar.title("🎬 Deep Cut")
page = st.sidebar.radio(
    "Navigate",
    [
        "⌕ Discover",
        "⚄ Roulette",
        "🗠 Insights",
        "⌯⌲ Explorer"
    ]
)

# ==================================================
# DISCOVER
# ==================================================

if page == "⌕ Discover":

    st.header("⌕ Discover")

    search_text = st.text_input("Title Search")

    col1, col2, col3 = st.columns(3)

    with col1:
        selected_types = st.multiselect(
            "Type",
            sorted(shows["type"].dropna().unique())
        )

    with col2:
        selected_prominence = st.multiselect(
            "Studio Prominence",
            ["Low", "Medium", "High"]
        )

    with col3:
        selected_tags = st.multiselect(
            "Tags",
            sorted(tags["tag_name"].tolist())
        )

    year_range = st.slider(
        "Release Year",
        int(shows["release_year"].min()),
        int(shows["release_year"].max()),
        (
            int(shows["release_year"].min()),
            int(shows["release_year"].max())
        )
    )

    filtered = shows.copy()

    filtered = filtered[
        filtered["release_year"].between(
            year_range[0],
            year_range[1]
        )
    ]

    if selected_types:
        filtered = filtered[
            filtered["type"].isin(selected_types)
        ]

    if selected_prominence:
        filtered = filtered[
            filtered["prominence"].isin(
                selected_prominence
            )
        ]

    if search_text:
        filtered = filtered[
            filtered["name"].str.contains(
                search_text,
                case=False,
                na=False
            )
        ]

    if selected_tags:

        matching_ids = set(filtered["show_id"])

        for tag_name in selected_tags:

            tag_row = tags[
                tags["tag_name"] == tag_name
            ]

            if len(tag_row):

                tag_id = tag_row.iloc[0]["tag_id"]

                tagged_shows = set(
                    show_tags[
                        show_tags["tag_id"] == tag_id
                    ]["show_id"]
                )

                matching_ids &= tagged_shows

        filtered = filtered[
            filtered["show_id"].isin(
                matching_ids
            )
        ]

    st.write(
        f"Showing **{len(filtered)}** matching shows"
    )

    filtered = filtered.sort_values(
        ["rank", "name"]
    )

    PAGE_SIZE = 5

    if "page_num" not in st.session_state:
        st.session_state.page_num = 0

    total_pages = max(
        1,
        (len(filtered) - 1) // PAGE_SIZE + 1
    )

    nav1, nav2, nav3 = st.columns([1,1,2])

    with nav1:
        if st.button("⬅ Previous"):
            st.session_state.page_num = max(
                0,
                st.session_state.page_num - 1
            )

    with nav2:
        if st.button("Next ➡"):
            st.session_state.page_num = min(
                total_pages - 1,
                st.session_state.page_num + 1
            )

    with nav3:
        st.write(
            f"Page {st.session_state.page_num + 1} of {total_pages}"
        )

    start = st.session_state.page_num * PAGE_SIZE
    end = start + PAGE_SIZE

    page_data = filtered.iloc[start:end]

    for _, row in page_data.iterrows():

        desc = ""

        if (
            pd.notna(row["description"])
            and str(row["description"]).strip()
        ):
            desc = f"<br><br>{row['description']}"

        st.markdown(
            f"""
            <div class="card">

            <h3>{row['name']}</h3>

            <b>{row['type']}</b>
            • {row['release_year']}
            • {row['studio_name']}
            • {row['prominence']} Prominence

            {desc}

            </div>
            """,
            unsafe_allow_html=True
        )

# ==================================================
# ROULETTE
# ==================================================

elif page == "⚄ Roulette":

    st.header("⚀⚄ Deep Cut Roulette")

    st.write(
        "Need something new? Don't know what to look for? Let me give you some quick options to choose from."
    )

    if "roulette_seed" not in st.session_state:
        st.session_state.roulette_seed = 0

    if st.button("Spin Again"):
        st.session_state.roulette_seed += 1

    roulette_pool = shows[
        shows["prominence"].isin(
            ["Low", "Medium"]
        )
    ]

    roulette = roulette_pool.sample(
        min(5, len(roulette_pool)),
        random_state=st.session_state.roulette_seed
    )

    for _, row in roulette.iterrows():

        st.markdown(
            f"""
            <div class="roulette-card">

            <h3>{row['name']}</h3>

            {row['type']}
            • {row['release_year']}

            <br>

            {row['studio_name']}
            • {row['prominence']} Prominence

            </div>
            """,
            unsafe_allow_html=True
        )

# ==================================================
# INSIGHTS
# ==================================================

elif page == "🗠 Insights":

    st.header("🗠 Collection Insights")

    st.subheader("Shows By Type")

    st.dataframe(
        shows["type"]
        .value_counts()
        .reset_index(),
        use_container_width=True
    )

    st.subheader("Studio Prominence Breakdown")

    st.dataframe(
        shows["prominence"]
        .value_counts()
        .reset_index(),
        use_container_width=True
    )

    st.subheader("Some Top Ranked Shows")

    st.dataframe(
        shows.sort_values("rank")
        [
            [
                "name",
                "rank",
                "release_year",
                "studio_name",
                "prominence"
            ]
        ]
        .head(5),
        use_container_width=True
    )

    st.subheader("Most Common Tags")

    tag_counts = (
        show_tags
        .groupby("tag_id")
        .size()
        .reset_index(name="Uses")
    )

    tag_counts = tag_counts.merge(
        tags,
        on="tag_id"
    )

    st.dataframe(
        tag_counts.sort_values(
            "Uses",
            ascending=False
        )
        [
            ["tag_name", "Uses"]
        ]
        .head(20),
        use_container_width=True
    )

# ==================================================
# EXPLORER
# ==================================================

elif page == "⌯⌲ Explorer":

    st.header("⌯⌲ Explore")

    selected_show = st.selectbox(
        "Choose a show",
        sorted(shows["name"].tolist())
    )

    selected_row = shows[
        shows["name"] == selected_show
    ].iloc[0]

    st.subheader(selected_row["name"])

    st.write(
        f"**Type:** {selected_row['type']}"
    )

    st.write(
        f"**Release Year:** {selected_row['release_year']}"
    )

    st.write(
        f"**Studio:** {selected_row['studio_name']}"
    )

    st.write(
        f"**Studio Prominence:** {selected_row['prominence']}"
    )

    if (
        pd.notna(selected_row["description"])
        and str(selected_row["description"]).strip()
    ):
        st.write("---")
        st.write(selected_row["description"])

    current_tags = tag_lookup[
        tag_lookup["show_id"]
        == selected_row["show_id"]
    ]

    st.subheader("Tags")

    for tag in sorted(
        current_tags["tag_name"]
        .dropna()
        .tolist()
    ):
        st.write(f"• {tag}")