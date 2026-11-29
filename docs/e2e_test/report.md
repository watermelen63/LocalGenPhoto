# 完整流程測試報告

測試日期：2026-11-27　結果：**通過**（本次 1 張、512×512）

流程：前端輸入 → 後端翻譯 → 生圖 → 寫入資料庫（JSON 檔與圖片資料夾） → 前端圖庫

| 步驟 | 檢查項目 | 結果 |
|---|---|---|
| 1. 前端輸入 | 填表單並按「生成圖片」 | 通過 |
| 2. 後端翻譯 | 中文提示詞與風格翻成英文 | 通過 |
| 3. 生圖 | 產生 512×512 圖片，約 88 秒 | 通過 |
| 4. 資料庫 | 寫入 `photo/`、`photo.json`、`chat_sessions.json` | 通過 |
| 5. 回到前端 | 預覽與圖庫顯示圖片 | 通過 |
| 6. 重新讀取 | 全新瀏覽器設定也能在圖庫看到 | 通過 |

JavaScript 錯誤：無。API 回傳的圖片和硬碟上的檔案內容完全一致。

## 1. 前端輸入

![前端輸入](1_input.png)

## 2. 生成中

![生成中](2_generating.png)

## 3. 後端整理

| | 內容 |
|---|---|
| 輸入提示詞 | 星街彗星在森林中散步，吸收新鮮的空氣，順便欣賞森林裡的風景 |
| 輸入風格 | 動漫風格 |
| 送給生圖模型 | `Hoshimachi Suisei walking in a forest, breathing in fresh air, enjoying the scenery of the forest, anime style` |

## 4. 生圖結果（預覽）

![預覽](3_preview.png)

## 5. 資料庫內容

[`data/photo.json`](../../data/photo.json) 新增的紀錄：

```json
{
  "image_id": "img_9c2145cd41b6",
  "filename": "img_9c2145cd41b6.png",
  "prompt": "Hoshimachi Suisei walking in a forest, breathing in fresh air, enjoying the scenery of the forest, anime style",
  "width": 512,
  "height": 512,
  "seed": 418399956,
  "created_at": "2026-11-27T12:39:49+00:00"
}
```

[`data/chat_sessions.json`](../../data/chat_sessions.json) 的紀錄（節錄）：

```json
{
  "prompt": "星街彗星在森林中散步，吸收新鮮的空氣，順便欣賞森林裡的風景",
  "style": "動漫風格",
  "proportion": "1:1",
  "resolution": "512",
  "num": "1",
  "example": "",
  "images": [{ "url": "http://127.0.0.1:8002/api/v1/images/img_9c2145cd41b6" }]
}
```

圖片檔：[`data/photo/img_9c2145cd41b6.png`](../../data/photo/img_9c2145cd41b6.png)

## 6. 前端圖庫

生成後的圖庫：

![圖庫](4_gallery.png)

全新瀏覽器設定開啟（資料從檔案讀回）：

![全新瀏覽器的圖庫](5_gallery_new_browser.png)

## 發現的問題與未測項目

- **角色不像本人**：翻譯的人名正確，但畫出來是棕髮男生，不是星街彗星。從多次結果看，生圖模型不認得這個角色。
- **圖庫依賴後端**：圖片網址指向 `:8002`，`image_api.py` 沒開時圖庫無法顯示圖片。
- **未測**：多張生成、其他比例與解析度、參考圖片（後端尚未支援）。
