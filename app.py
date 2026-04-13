import streamlit as st
from openai import OpenAI

# 1. ページの設定
st.set_page_config(page_title="AI献立＆ダイエットコンシェルジュ", layout="wide", page_icon="🥗")

# 2. APIキーの読み込み
client = None
try:
    if "OPENAI_API_KEY" in st.secrets:
        client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
    else:
        st.error("⚠️ '.streamlit/secrets.toml' に APIキーが見つかりません。")
except Exception as e:
    st.error(f"⚠️ 設定エラー: {e}")

# --- メイン画面 ---
st.title("🥗 AI自動生成！一週間の献立＆買い物リスト")

# 3. サイドバー設定
with st.sidebar:
    st.header("👤 プロフィール設定")
    mode = st.radio("プランを選択", ["通常メニュー", "ダイエットメニュー"])
    
    col1, col2 = st.columns(2)
    with col1:
        count = st.number_input("人数 (人前)", min_value=1, value=2)
    with col2:
        age = st.number_input("年齢", min_value=1, value=30)
    
    dislikes = st.text_input("苦手な食べ物", placeholder="例：納豆、レバー")

    # 【新機能①】自由入力オーダー欄
    st.divider()
    st.subheader("📝 特別なリクエスト（任意）")
    special_order = st.text_area(
        "AIへの個別注文", 
        placeholder="例：旬の野菜を使ってほしい、子供が喜ぶメニュー、1食は麺類を入れたい、など自由に入力してください。",
        help="特になければ空欄でOKです。"
    )

    target_cal = 2000
    if mode == "ダイエットメニュー":
        st.divider()
        st.subheader("🔥 ダイエット目標")
        height = st.number_input("身長 (cm)", value=160)
        weight = st.number_input("現在の体重 (kg)", value=65)
        target_w = st.number_input("目標体重 (kg)", value=60)
        days = st.number_input("達成期間 (日後)", min_value=7, value=60)
        
        bmr = 9.2 * weight + 3.1 * height - 4.3 * age + 447
        total_burn = bmr * 1.5
        daily_cut = ((weight - target_w) * 7200) / days
        target_cal = int(total_burn - daily_cut)
        if target_cal < 1000: target_cal = 1200
        st.success(f"🎯 目標：1日 {target_cal} kcal")

# --- メイン画面：ボタンの表示 ---
st.divider()
st.subheader("🚀 献立を作成する")

if st.button("✨ 一週間分の献立をAIに作ってもらう", type="primary", use_container_width=True):
    if client is None:
        st.error("APIキーが設定されていないため、AIを呼び出せません。")
    else:
        # 特別オーダーがある場合のみ指示に追加する
        additional_prompt = f"- 個別リクエスト: {special_order}" if special_order else ""

        # AIへの指示（【新機能②】食材の使い回しを強く意識させる指示を追加）
        prompt = f"""
        あなたはプロの管理栄養士であり、節約の達人でもあります。
        以下の条件で、一週間分（月〜日）の献立と買い物リストを日本語で作成してください。
        
        【基本条件】
        - 1日の合計摂取カロリー: 約{target_cal}kcal
        - 人数: {count}人前
        - 苦手な食材: {dislikes}
        {additional_prompt}
        
        【食材使い回し・節約ルール（最重要）】
        - 買い物リストの項目を減らすため、同じ食材を複数の日に使い回すメニューを構成してください。
        - 例：月曜に大根を1本買ったら、月曜は煮物、水曜はサラダ、金曜は味噌汁の具にするなど。
        - 大容量で安い食材を効率よく使い切る等の工夫をしてください。
        - スーパー等で購入できる食材を前提とし、珍しい食材、手に入りにくい食材は避けてください。
        - 買い物リストは、一週間で必要な「合計分量」をカテゴリ別に記載してください。
        
        【出力形式】
        1. タイトル
        2. 献立表（月〜日の3食分）
        3. 分量付き買い物リスト（カテゴリ別）
        4. 今回の「食材使い回し」のポイント解説
        """

        with st.spinner("AIが節約と栄養を考えながら献立を作成中..."):
            try:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": prompt}]
                )
                st.markdown("---")
                st.markdown(response.choices[0].message.content)
                st.balloons()
            except Exception as e:
                st.error(f"AI呼び出しエラー: {e}")

st.divider()
st.caption("© 2026 AI献立コンシェルジュ")