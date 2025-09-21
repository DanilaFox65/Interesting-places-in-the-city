from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException
from io import BytesIO
from utils.minio_client import upload_file_to_minio
from typing import List

router = APIRouter(prefix="/images", tags=["images"])


@router.post("/upload", response_model=dict)
async def upload_image(file: UploadFile = File(...)):
    try:
        # Чтение данных из файла
        file_data = await file.read()
        # Генерация уникального имени файла
        file_name = f"{uuid4()}/{file.filename}"

        # Загружаем файл в MinIO
        image_url = upload_file_to_minio(BytesIO(file_data), file_name)

        if not image_url:
            raise HTTPException(status_code=500, detail="Ошибка загрузки изображения в MinIO")

        # Возвращаем ссылку на загруженное изображение
        return {"image_url": image_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки изображения: {str(e)}")
