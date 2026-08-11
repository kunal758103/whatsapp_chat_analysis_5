import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import preprocessor
import helper

# ---------------- Page config ----------------
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    layout="wide"
)

st.sidebar.title("📊 WhatsApp Chat Analyzer")

# ---------------- File upload ----------------
uploaded_file = st.sidebar.file_uploader("Upload WhatsApp chat (.txt)")

if uploaded_file is not None:
    data = uploaded_file.getvalue().decode("utf-8")
    df = preprocessor.preprocess(data)

    # Fetch users
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')

    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis for", user_list)

    if st.sidebar.button("Show Analysis"):

        # --------- Top statistics ---------
        st.title("📌 Top Statistics")
        num_messages, words, media, links = helper.fetch_stats(selected_user, df)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Messages", num_messages)
        col2.metric("Words", words)
        col3.metric("Media", media)
        col4.metric("Links", links)

        # --------- Monthly timeline ---------
        st.title("📅 Monthly Timeline")
        timeline = helper.monthly_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(timeline['time'], timeline['message'], color='green')
        plt.xticks(rotation=90)
        st.pyplot(fig)

        # --------- Daily timeline ---------
        st.title("📆 Daily Timeline")
        daily = helper.daily_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(daily['only_date'], daily['message'], color='black')
        plt.xticks(rotation=90)
        st.pyplot(fig)

        # --------- Activity map ---------
        st.title("🗓 Activity Map")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Most Busy Day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='purple')
            plt.xticks(rotation=90)
            st.pyplot(fig)

        with col2:
            st.subheader("Most Busy Month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='orange')
            plt.xticks(rotation=90)
            st.pyplot(fig)

        # --------- Heatmap ---------
        st.title("🔥 Weekly Activity Heatmap")
        heatmap = helper.activity_heatmap(selected_user, df)
        fig, ax = plt.subplots()
        sns.heatmap(heatmap, cmap="YlOrRd")
        st.pyplot(fig)

        # --------- Most busy users ---------
        if selected_user == "Overall":
            st.title("👥 Most Active Users")
            x, new_df = helper.most_busy_users(df)

            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='red')
                plt.xticks(rotation=90)
                st.pyplot(fig)

            with col2:
                st.dataframe(new_df)

        # --------- WordCloud ---------
        st.title("☁️ Word Cloud")
        wc = helper.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots()
        ax.imshow(wc)
        ax.axis("off")
        st.pyplot(fig)

        # --------- Most common words ---------
        st.title("📝 Most Common Words")
        common_df = helper.most_common_words(selected_user, df)
        fig, ax = plt.subplots()
        ax.barh(common_df[0], common_df[1])
        st.pyplot(fig)

        # --------- Emoji analysis ---------
        st.title("😀 Emoji Analysis")
        emoji_df = helper.emoji_helper(selected_user, df)

        if emoji_df.empty:
            st.info("No emojis found")
        else:
            col1, col2 = st.columns(2)
            col1.dataframe(emoji_df)
            with col2:
                fig, ax = plt.subplots()
                ax.pie(
                    emoji_df[1].head(),
                    labels=emoji_df[0].head(),
                    autopct="%0.2f%%"
                )
                st.pyplot(fig)
