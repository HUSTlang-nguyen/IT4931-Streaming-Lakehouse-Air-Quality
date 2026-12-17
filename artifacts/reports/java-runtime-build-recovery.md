# Kiểm tra lỗi build Java trên Windows — 17/12/2026

## Kết luận và nguồn lỗi

Log người dùng báo `Version '17.0.20.1+1-1~deb12u1' for 'openjdk-17-jre-headless' was not found`. Dockerfile của bản cũ yêu cầu đúng phiên bản đó trong kho APT đang thay đổi theo thời gian. Đây là dependency của image container; việc cài Python host đã thành công trong log.

Khi bắt đầu kiểm tra, checkout local là `main` tại `f39b307`, working tree sạch. Sau `git fetch origin main`, remote là `a53286b`, local chậm hai commit. Commit `4389c21` đã sửa pin thành `17.0.21.1+2-1~deb12u1` và suy ra `JAVA_HOME` từ binary Java để hỗ trợ amd64/arm64. PR #4 merge commit đó vào main lúc 14:11:13 +07:00 ngày 17/12/2026.

`git diff 4389c21 a53286b -- infra/spark/Dockerfile` rỗng: merge giữ nguyên bản sửa. Không có bằng chứng xung đột merge làm mất thay đổi Java. Log lỗi sử dụng pin cũ; cần cập nhật checkout trước khi build lại.

## Kiểm chứng thực tế

Source runtime: `a53286b`; host Windows/PowerShell, Docker Desktop Linux engine 29.9.2. Image được build trên Linux x86_64, không có image `air-quality-runtime:3.5.6` trước lần kiểm tra.

```powershell
git fetch origin main
git merge --ff-only origin/main
docker build --progress plain -f infra/spark/Dockerfile -t air-quality-runtime:3.5.6 .
.venv/Scripts/python.exe -m pytest tests/unit -q
.venv/Scripts/python.exe scripts/verify_repository.py
```

- Build toàn bộ Dockerfile exit 0; APT cài `openjdk-17-jre-headless:amd64` bản `17.0.21.1+2-1~deb12u1` thành công.
- Image config ID: `sha256:e3ff8f4517cbc1a0e384a3ba2b138253dd711311c4ef6783e964427fe4f6c56c`.
- Container kiểm tra tạm dùng `--rm --network none --memory 1800m --cpus 2`, chỉ mount script kiểm tra read-only; không mount dữ liệu hoặc volume dự án. Exit 0.
- Trong container: Python 3.11.13, Java 17.0.21.1, Spark 3.5.6; `JAVA_HOME=/usr/lib/jvm/java-current` trỏ tới `/usr/lib/jvm/java-17-openjdk-amd64`.
- `python -m pip check` pass; Spark `local[2]` tính `SUM(id)` cho `range(5)` bằng 10.
- Unit tests: 29 passed. Kiểm repository: Python syntax, TOML, links, secret và diff pass; kiểm tra cuối chạy sau khi cập nhật tài liệu.

## Thay đổi và giới hạn

Bản sửa Dockerfile đã có trong PR #4; lần kiểm tra này đồng bộ main local và bổ sung README về cập nhật checkout, nhận diện lỗi APT và phân biệt thông báo pull image với lỗi build cuối cùng.

Đây là kiểm chứng build/runtime Java và Spark local, không phải nghiệm thu lại toàn bộ Kafka/Redis/Iceberg/dashboard hay OpenAQ live. Các kết quả tháng 10 và lần chạy Mac được giữ nguyên provenance. Log build và script kiểm tra nằm trong `artifacts/local/` bị Git ignore. Không khởi động pipeline hoặc sửa/xóa volumes.
