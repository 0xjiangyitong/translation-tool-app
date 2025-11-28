import streamlit as st
import pandas as pd
from deep_translator import GoogleTranslator
from io import BytesIO

# --- Streamlit 配置主题（模拟 Apple 简洁风格） ---
# 注意：Streamlit 无法完全复制 Apple 官网的复杂 CSS/字体，
# 但可以通过设置 Theme 来接近其简洁、高对比度的风格。
def set_apple_like_style():
    # 1. 设置 Page 配置
    st.set_page_config(
        page_title="多语言批量翻译工具", 
        layout="wide",
        # 使用 Streamlit 提供的 Light 主题作为基础，并进行定制
        initial_sidebar_state="collapsed"
    )

    # 2. 注入自定义CSS以优化字体、容器和留白
    st.markdown(
        """
        <style>
        /* 1. 字体和行高优化 (模仿 Apple 使用的 San Francisco 或类似字体) */
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');
        html, body, [class*="st-"] {
            font-family: 'Roboto', sans-serif; /* 选用干净、现代的Roboto */
            font-weight: 400;
        }

        /* 2. 标题居中和加大，删除副标题 */
        .st-emotion-cache-1jri6cd {
            text-align: center;
        }
        .st-emotion-cache-14glk9g {
            padding-top: 2rem; /* 顶部留白 */
            padding-bottom: 2rem; /* 底部留白 */
            max-width: 80%; /* 限制内容宽度，增加两侧留白 */
            margin: auto; /* 居中 */
        }
        h1 {
            font-weight: 600; /* 加粗 */
            font-size: 2.5rem; /* 增大字体 */
            letter-spacing: -0.02em; /* 紧缩字距，模仿 Apple 设计 */
            padding-bottom: 1rem;
            border-bottom: 1px solid #f0f0f0; /* 底部细线分隔 */
        }
        
        /* 3. 输入框和按钮样式 */
        .stButton>button {
            border: 1px solid #007aff; /* Apple Blue 边框 */
            color: white; 
            background-color: #007aff; /* Apple Blue 背景 */
            font-weight: 500;
            transition: background-color 0.2s, border-color 0.2s;
        }
        .stButton>button:hover {
            background-color: #005bb5;
            border-color: #005bb5;
        }
        .stTextArea {
            box-shadow: 0 1px 3px rgba(0,0,0,0.08); /* 略微的阴影 */
            border-radius: 8px;
        }
        
        /* 4. 警告和成功信息样式 */
        .st-emotion-cache-gh2j6y { /* Streamlit success message container */
            border-left: 5px solid #007aff !important; /* 成功信息使用 Apple Blue */
            background-color: #f0f8ff !important;
            color: #1c1c1e !important;
            border-radius: 4px;
        }
        
        /* 5. 隐藏 Streamlit 默认的页脚和菜单 */
        #MainMenu, footer {
            visibility: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

set_apple_like_style()

# 1. 页面基础设置
st.title("多语言批量翻译工具 - 支持导出Excel")

# 2. 定义语言列表和对应的代码 (严格按照你的顺序要求)
# 键是显示的名称，值是Google翻译的语言代码
LANG_MAP = {
    "英文": "en",
    "越南语": "vi",
    "缅甸语": "my",
    "印尼语": "id",
    "西班牙语": "es",
    "法语": "fr",
    "土耳其语": "tr",
    "柬埔寨语": "km", 
    "泰语": "th",
    "葡语": "pt",
    "俄语": "ru",
    "阿拉伯语": "ar",
    "德语": "de",
    "日语": "ja",
    "韩语": "ko",
    "繁体中文": "zh-TW",
    "意大利语": "it",
    "波兰语": "pl",
    "罗马尼亚语": "ro",
    "荷兰语": "nl",
    "瑞典语": "sv",
    "印地语": "hi"
}

# --- 新增功能：选择翻译模式 ---
mode = st.radio(
    "选择翻译模式：",
    ('批量翻译所有语种', '仅翻译英文'),
    horizontal=True,
    index=0 # 默认选择批量翻译
)

# 3. 输入区域
placeholder_text = "请在此粘贴中文内容 (每行一条，支持批量)："
source_text = st.text_area(placeholder_text, height=200, help="每条内容占一行，系统将按行翻译。", key="input_text")


# 4. 核心逻辑
if st.button("开始翻译", type="primary"):
    if not source_text.strip():
        st.warning("请先输入内容！")
    else:
        # 将输入的内容按行分割，并去除空行
        lines = [line.strip() for line in source_text.split('\n') if line.strip()]
        
        if not lines:
            st.warning("没有检测到有效文本。")
        else:
            # 根据模式确定要翻译的语言列表
            if mode == '仅翻译英文':
                target_langs = {"英文": "en"}
            else:
                target_langs = LANG_MAP
                
            # 初始化结果字典，第一列是中文
            result_data = {"中文": lines}
            
            # 创建进度条
            st.subheader("翻译进度")
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_steps = len(target_langs)
            
            # 开始循环翻译每一种语言
            for idx, (lang_name, lang_code) in enumerate(target_langs.items()):
                status_text.text(f"正在翻译：{lang_name} ...")
                
                translator = GoogleTranslator(source='zh-CN', target=lang_code)
                
                try:
                    # 批量翻译当前语言
                    translated_batch = [translator.translate(line) for line in lines]
                    result_data[lang_name] = translated_batch
                except Exception as e:
                    st.error(f"翻译 {lang_name} 时出错: {e}")
                    result_data[lang_name] = ["翻译错误"] * len(lines)
                
                # 更新进度条
                progress_bar.progress((idx + 1) / total_steps)

            status_text.text("翻译完成！")
            
            # 5. 生成表格和下载
            
            # 确保 Excel 列的顺序与要求一致
            required_cols = ["中文"] + list(target_langs.keys())
            
            df = pd.DataFrame(result_data, columns=required_cols)
            
            st.success(f"翻译成功！共翻译 {len(lines)} 条内容，目标语种：{len(target_langs)} 个")
            
            # 在网页上预览表格
            st.markdown("---")
            st.subheader("翻译结果预览 (前 5 条)")
            st.dataframe(df.head(), use_container_width=True)
            
            # 导出为 Excel
            # 将 DataFrame 转换为 Excel 字节流
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # index=False 确保中文内容不被写入为索引
                df.to_excel(writer, index=False, sheet_name='Translations')
            
            st.markdown("---")
            st.download_button(
                label="📥 点击下载 Excel 翻译文档",
                data=output.getvalue(),
                file_name="multi-language-translation.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
            # 6. 清理进度条和状态信息
            progress_bar.empty()
            status_text.empty()
