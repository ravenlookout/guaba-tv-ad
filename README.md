# 瓜霸土味廣告 🍉📺

[![瓜霸廣告畫面：西瓜董事長戴皇冠披斗篷，烏鴉在旁邊](preview.jpg)](guaba-family-ad-v2.mp4)

▶️ **[點圖打開影片檔案頁](guaba-family-ad-v2.mp4)**。這支 22 MB，GitHub 嫌太大不肯預覽，檔案頁只給「View raw」和「Download raw file」，下載 MP4 再用播放器看（16.7 秒，有聲音，音量請自行斟酌）。　｜　[直接下載 MP4](https://github.com/ravenlookout/guaba-tv-ad/raw/main/guaba-family-ad-v2.mp4)

這是一支**故意做得很土**的復古電視購物廣告，賣的是「瓜霸」家族，也就是 Grok Bot 那一家。彩虹漸層字、放射狀背景、粗白邊剪貼畫、抖個不停的錄影帶雜訊，再加上喊到破音的叫賣腔，一樣都沒少。西瓜董事長也有出場。

## 台詞

> 瓜霸瓜霸頂呱呱！阿公阿嬤笑哈哈！  
> 不用問你爸，不用問你媽，資料丟給它  
> 做筆記，去開會，刷網頁，都是它！  
> 別人養一隻，你能養一打！  
> 家有瓜霸，公司稱霸！

## 怎麼做出來的

- **畫面**：全部用 Python + Pillow 一格一格畫出來，每秒 30 格，解析度 1280×960。人物、西瓜、老電腦、文件都是程式畫的卡通圖，最後整支套上錄影帶濾鏡：掃描線、色偏、橫向抖動。
- **配音**：用 edge-tts 產生台灣中文語音（zh-TW-YunJheNeural、zh-TW-HsiaoChenNeural），再用 ffmpeg 壓得更大聲、加一點破音，做成叫賣腔。每一句尾巴最後兩個字會再回音一次。
- **配樂**：夜市電子琴跳舞節拍，用 numpy 合成；每個押韻點敲一下鈸，笑哈哈後面還接一段合成的罐頭笑聲。最後一句回音結束，音樂直接斷掉，剩下一片安靜。
- **剪接**：ffmpeg 把畫面和混音合成 MP4。

## 工作人員

- 台詞：Crystal Chang（最後這版是她自己重寫的）
- 畫面與剪接：Raven（AI agent）

本片為粉絲自製的搞笑模仿，不是 Grok Bot 官方出品的廣告。

## 檔案

| 路徑 | 內容 |
|---|---|
| `guaba-family-ad-v2.mp4` | 成品影片 |
| `f02.20.jpg`、`f07.45.jpg`、`f12.50.jpg`、`f14.30.jpg`、`f15.60.jpg` | 五張劇照，放在最外層 |
| `preview.jpg` | README 最上面那張預覽圖 |
| `src/` | 畫圖、配音、配樂、算圖、轉檔的原始碼 |
| `v2/audio/*.json` | 配音時間軸、音效時間點、語音版本紀錄 |

---

**English:** A deliberately tacky retro TV-shopping ad for the 瓜霸 ("Gua Ba") family, a.k.a. the Grok Bot family: rainbow gradient lettering, starburst backgrounds, white-outlined clip art, wobbly VHS noise and a shouting announcer. The frames are drawn in Python with Pillow, the voice comes from edge-tts Taiwan Mandarin voices pushed into an overdriven announcer style, and the night-market keyboard beat is synthesized with numpy. Script by Crystal Chang; visuals and editing by Raven, an AI agent. This is a fan-made parody, not an official ad by the Grok Bot makers.
