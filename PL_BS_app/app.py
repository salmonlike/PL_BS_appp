import streamlit as st
import pandas as pd

st.set_page_config(page_title="超シンプル PL/BS", page_icon="📊", layout="wide")
st.title("📊 超シンプル PL / BS（採用事業用）")

# -----------------------
# 初期データ（行は自由に増減できる）
# 区分: "PL" or "BS"
# サブ区分: PL→「売上」「費用」 / BS→「資産」「負債」「純資産」
# -----------------------
DEFAULT = pd.DataFrame([
    {"区分":"PL","サブ区分":"売上","科目":"売上高","金額":0},
    {"区分":"PL","サブ区分":"費用","科目":"原価・外注費","金額":0},
    {"区分":"PL","サブ区分":"費用","科目":"販管費","金額":0},
    {"区分":"BS","サブ区分":"資産","科目":"現金・預金","金額":0},
    {"区分":"BS","サブ区分":"負債","科目":"買掛金","金額":0},
    {"区分":"BS","サブ区分":"純資産","科目":"資本金","金額":0},
])

if "table" not in st.session_state:
    st.session_state.table = DEFAULT.copy()

with st.sidebar:
    st.header("📁 データ入出力")
    # 保存
    csv_bytes = st.session_state.table.to_csv(index=False).encode("utf-8-sig")
    st.download_button("CSVをダウンロード", data=csv_bytes, file_name="pl_bs_simple.csv", mime="text/csv")

    # 読込
    up = st.file_uploader("CSVを読み込み", type=["csv"])
    if up:
        try:
            df = pd.read_csv(up)
            # 必須列を補完
            for col in ["区分","サブ区分","科目","金額"]:
                if col not in df.columns:
                    df[col] = DEFAULT[col]
            # 型調整
            df = df[["区分","サブ区分","科目","金額"]].copy()
            df["金額"] = pd.to_numeric(df["金額"], errors="coerce").fillna(0)
            st.session_state.table = df
            st.success("読み込み完了")
        except Exception as e:
            st.error(f"読み込みエラー: {e}")

st.caption("※『科目名（勘定項目）』は直接書き換えOK。行の追加・削除もOKです。")
edited = st.data_editor(
    st.session_state.table,
    num_rows="dynamic",              # 行の追加・削除を許可
    use_container_width=True,
    column_config={
        "区分": st.column_config.SelectboxColumn(options=["PL","BS"]),
        "サブ区分": st.column_config.SelectboxColumn(options=["売上","費用","資産","負債","純資産"]),
        "科目": st.column_config.TextColumn(),
        "金額": st.column_config.NumberColumn(step=1000, format="%.0f"),

    }
)
st.session_state.table = edited

# -----------------------
# 集計（超シンプル）
# -----------------------
df = st.session_state.table.copy()
df["金額"] = pd.to_numeric(df["金額"], errors="coerce").fillna(0)

# PL
pl_sales  = df[(df["区分"]=="PL") & (df["サブ区分"]=="売上")]["金額"].sum()
pl_costs  = df[(df["区分"]=="PL") & (df["サブ区分"]=="費用")]["金額"].sum()
pl_profit = pl_sales - pl_costs

# BS
asset   = df[(df["区分"]=="BS") & (df["サブ区分"]=="資産")]["金額"].sum()
liab    = df[(df["区分"]=="BS") & (df["サブ区分"]=="負債")]["金額"].sum()
equity  = df[(df["区分"]=="BS") & (df["サブ区分"]=="純資産")]["金額"].sum()
right   = liab + equity
diff    = asset - right

# -----------------------
# ひと目サマリー
# -----------------------
st.markdown("### ✅ サマリー")
c1,c2,c3,c4,c5 = st.columns(5)
with c1: st.metric("売上合計", f"{int(pl_sales):,}")
with c2: st.metric("費用合計", f"{int(pl_costs):,}")
with c3: st.metric("PL利益(=売上-費用)", f"{int(pl_profit):,}")
with c4: st.metric("資産合計", f"{int(asset):,}")
with c5: st.metric("負債+純資産", f"{int(right):,}")

if abs(diff) > 1e-6:
    st.warning(f"貸借不一致：資産 - (負債+純資産) = {int(diff):,}")
else:
    st.success("貸借一致しています")

# -----------------------
# 明細（オプション表示）
# -----------------------
with st.expander("明細を表示"):
    st.dataframe(df.sort_values(["区分","サブ区分","科目"]), use_container_width=True)
