from fastapi import FastAPI, HTTPException, Query 
from fastapi.responses import FileResponse
import yt_dlp
import os
import uuid # لتوليد أسماء ملفات فريدة

app = FastAPI()

# مجلد مؤقت لحفظ الفيديوهات قبل إرسالها للهاتف
DOWNLOAD_DIR = "temp_downloads"
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

@app.get("/get_info")
def get_info(url: str):
    """هذه الدالة تجعل فلاتر يعرض صورة الفيديو وعنوانه قبل التحميل"""
    try:
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get('title'),
                "thumbnail": info.get('thumbnail'),
                "platform": info.get('extractor'),
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/download")
def download_video(url: str):
    """هذه الدالة هي التي تضغط عليها من فلاتر"""
    # توليد اسم ملف فريد لتجنب التداخل بين المستخدمين
    file_id = str(uuid.uuid4())
    file_path = f"{DOWNLOAD_DIR}/{file_id}.%(ext)s"
    
    ydl_opts = {
        'format': 'best', # نختار أفضل جودة مدمجة (صوت وصورة) لتسهيل الأمر على الموبايل
        'outtmpl': file_path,
        'noplaylist': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            # الحصول على المسار الفعلي للملف بعد التحميل (لأن الامتداد قد يتغير)
            actual_file_path = ydl.prepare_filename(info)
            
            # إرسال الملف إلى تطبيق فلاتر
            return FileResponse(
                path=actual_file_path,
                filename=f"video.mp4",
                media_type='video/mp4'
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)