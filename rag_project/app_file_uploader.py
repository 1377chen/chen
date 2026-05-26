import streamlit as st
import os
from pathlib import Path
from knowledge_base import check_md5, save_md5, get_string_md5
import config_data as config

# 页面配置
st.set_page_config(
    page_title="知识库更新服务",
    page_icon="📚",
    layout="wide"
)

# 添加网页标题
st.title("📚 知识库更新服务")
st.markdown("---")

# 项目路径配置
PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / "data"

# 确保data目录存在
DATA_DIR.mkdir(exist_ok=True)

# 侧边栏
with st.sidebar:
    st.header("📂 本地知识库")
    st.info("本项目以\"某东商品衣服\"为例，以衣服属性构建本地知识。使用者可以**自由更新**本地知识，用户问题的答案也是**基于本地知识**生成的。")
    
    # 显示当前知识库文件
    if DATA_DIR.exists():
        files = list(DATA_DIR.glob("*.txt"))
        if files:
            st.success(f"✅ 当前知识库包含 {len(files)} 个文件")
            for file in files:
                file_size = file.stat().st_size / 1024  # KB
                st.markdown(f"📄 `{file.name}` ({file_size:.1f} KB)")
        else:
            st.warning("⚠️ 知识库为空，请上传文件")
    else:
        st.error("❌ data目录不存在")
    
    # 显示MD5记录信息
    if os.path.exists(config.MD5_PATH):
        with open(config.MD5_PATH, 'r', encoding='utf-8') as f:
            md5_records = [line.strip() for line in f.readlines() if line.strip()]
        st.metric("已处理文件数", len(md5_records))

# 主内容区
st.header("📤 上传TXT文件")
st.markdown("支持上传TXT格式的文本文件作为本地知识库")

# 文件上传器
uploaded_file = st.file_uploader(
    label="请上传TXT文件",
    type=['txt'],
    accept_multiple_files=False,  # False表示仅接受一个文件的上传
    help="请选择一个TXT文件进行上传"
)

if uploaded_file is not None:
    # 提取文件的信息
    file_name = uploaded_file.name
    file_type = uploaded_file.type
    file_size = uploaded_file.size / 1024  # KB
    
    st.subheader(f"📋 文件名: {file_name}")
    st.write(f"**格式**: {file_type} | **大小**: {file_size:.2f} KB")
    
    # 读取文件内容
    text = uploaded_file.getvalue().decode("utf-8")
    
    # 计算MD5值
    file_md5 = get_string_md5(text)
    st.write(f"**MD5**: `{file_md5}`")
    
    # 检查是否已处理过
    is_duplicate = check_md5(file_md5)
    
    if is_duplicate:
        st.error(f"⚠️ **文件已存在！** MD5值 `{file_md5}` 已记录，该文件内容已处理过，请勿重复上传。")
        st.info(" 提示：如果确实需要更新此文件，请先在下方知识库管理中删除旧版本，然后重新上传。")
    else:
        st.success("✅ **文件内容新颖**，可以保存到知识库")
        
        # 显示文件内容预览
        st.subheader("📝 文件内容预览")
        st.text_area(
            label="内容",
            value=text,
            height=300,
            disabled=True
        )
        
        # 保存文件按钮
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("💾 保存到知识库", use_container_width=True):
                # 保存文件到data目录
                save_path = DATA_DIR / file_name
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(text)
                
                # 记录MD5
                save_md5(file_md5)
                
                st.success(f"✅ 文件已保存到: `{save_path}`")
                st.success(f"✅ MD5记录已更新: `{file_md5}`")
                st.rerun()  # 刷新页面
        
        with col2:
            if st.button("🚫 取消", use_container_width=True):
                st.info("已取消上传")

st.markdown("---")

# 知识库管理
st.header("📚 知识库管理")

# 显示所有知识库文件
if DATA_DIR.exists():
    files = list(DATA_DIR.glob("*.txt"))
    
    if files:
        # 使用选项卡显示不同文件
        tab_names = [f.name for f in files]
        tabs = st.tabs(tab_names)
        
        for tab, file in zip(tabs, files):
            with tab:
                # 读取文件内容
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read()
                
                file_size = file.stat().st_size / 1024  # KB
                
                # 计算MD5
                content_md5 = get_string_md5(content)
                
                # 显示文件信息
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.markdown(f"**📄 {file.name}**")
                with col2:
                    st.metric("文件大小", f"{file_size:.1f} KB")
                with col3:
                    st.metric("MD5", content_md5[:8] + "...")
                with col4:
                    # 删除按钮
                    if st.button("🗑️ 删除", key=f"delete_{file.name}"):
                        file.unlink()
                        st.success(f"已删除: {file.name}")
                        st.rerun()
                
                # 显示文件内容
                st.text_area(
                    label="文件内容",
                    value=content,
                    height=400,
                    key=f"content_{file.name}"
                )
    else:
        st.info("📭 知识库为空，请上传文件")
else:
    st.error(" 知识库目录不存在")

# 底部说明
st.markdown("---")
st.markdown("""
### 💡 使用说明
1. **上传文件**: 点击"请上传TXT文件"按钮，选择TXT格式的知识库文件
2. **MD5检查**: 系统自动计算文件MD5值，检查是否与已处理过的文件重复
3. **防止重复**: 如果文件内容已存在，系统会提示"文件已存在"，避免重复上传
4. **查看内容**: 上传后可预览文件内容
5. **保存知识库**: 点击"保存到知识库"按钮，文件将保存到 `data/` 目录，同时记录MD5值
6. **管理知识库**: 在下方选项卡中可查看、编辑或删除已上传的知识库文件
7. **自由更新**: 随时可以上传新的知识库文件，系统会自动更新
""")
