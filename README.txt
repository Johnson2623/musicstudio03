聲紋 Studio PRO
直接開啟 index.html。建議 Chrome 或 Edge。按「試用範例」即可編輯指令。JSON 可保存三版、分析和文字，不包含音訊。多首 MP3 依序分析，最後一首是主參考。融合採用曲風排序與加權平均速度。音訊分析在瀏覽器進行，AI 辨識與作詞需從 jsDelivr 及 Hugging Face 載入程式和模型，若本機檔案模式受限，可在解壓資料夾執行 python -m http.server 8765 --bind 127.0.0.1 再開啟 http://127.0.0.1:8765/ 。請勿將私人輸出資料夾公開。
把 Styles、Lyrics、Exclude 分別貼到 Suno。進階參數由你手動調整。回匯後如需保留舊版請先儲存 JSON，再套用修正。

選用進階分析（獨立命令列工具）
需 Python 3.11、FFmpeg、數 GB 可用空間，建議使用有足夠記憶體的桌機。在解壓目錄開啟終端機。
python -m venv .venv
Windows 執行 .venv\Scripts\activate.bat （命令提示字元）
macOS 或 Linux 執行 source .venv/bin/activate
python -m pip install -r requirements.txt
python studio.py --lyrics "歌曲.mp3" "第二首.mp3"
可移除 --lyrics 跳過 Whisper small 歌詞辨識。首次執行需下載模型，CPU 可能較久。
每次產生新的 Studio- 開頭目錄，依序放置六軌 WAV（人聲、鼓、貝斯、吉他、鋼琴、其他）、analysis.json、可選的 lyrics.txt 與時間軸 lyrics.lrc。可將 lyrics.txt 貼回網頁。JSON 中 rms 是各軌均方根振幅，energy_8s 為每八秒相對能量，chords_2s 為約每兩秒一個大小三和弦估計，N 為未定。人聲音高取較響片段的第 10 至 90 百分位。分軌可能殘留其他聲音，鋼琴分離及和弦估計尤其需人工核對。高能量區不一定是副歌。已用語音混合節拍及合成和弦測試，真實歌曲仍須核對。

新版使用說明
1. 歌詞辨識預設中文。英文、日文、韓文、法文、西班牙文請先變更語言。時間碼可以從「匯入分軌報告與時間軸」匯出。
2. 網頁版作詞預設 CPU 模式。模型約 790 MB，依裝置可能需數分鐘，建議至少 12 GB 記憶體。WebGPU 模式約 1.8 GB。瀏覽器快取空間不足時可能需要重新下載。
3. 將套件輸出的 analysis.json 和 lyrics.lrc 一起選取匯入。各軌強度為相對音量，無法保證樂器實際存在。點選時間可試聽對應 MP3。按「匯入歌詞並套用分析」前可修改編曲提示。和弦每兩秒估算一次，N 表示伴奏能量或音高資訊不足。
4. 「版本紀錄與收藏」保存每一版輸出、評分與收藏狀態。儲存 JSON 才能在日後還原。匯入的報告只保留編曲提示及時間軸，請自行保存分軌 WAV 與原報告。
5. 如需直接使用較小的辨識模型，可將環境變數 STUDIO_WHISPER 設定為 tiny 或本機 faster-whisper 模型資料夾路徑。
6. CPU 作詞預設短句試寫。長段生成可能超過數分鐘。tokens 是模型的輸出上限，並非精確字數，到達上限可能截斷句子。請核對草稿後再替換。
