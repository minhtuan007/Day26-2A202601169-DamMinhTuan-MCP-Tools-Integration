# Personal Log Analysis MCP Server

## Thông tin học viên

- Họ tên: **Đinh Huy Mạnh**
- Mã học viên: **2A202601677**

## Use case thực tế

### Công việc hiện tại

Khi một ứng dụng có sự cố, tôi phải mở file log, tìm các dòng chứa `ERROR`, đọc từng dòng và xác định lỗi gần nhất.

### Cách làm thủ công

1. Mở file log trong editor hoặc terminal.
2. Tìm kiếm theo keyword như `ERROR`, `WARNING` hoặc mã đơn hàng.
3. Cuộn xuống cuối file để lấy các lỗi mới nhất.
4. Sao chép các dòng liên quan để phân tích.

### Input và output

- Input: tên file log, keyword và số kết quả tối đa.
- Output: các dòng khớp, số dòng, timestamp, level và message.

Server đọc dữ liệu thật từ `data/app.log`; kết quả không được hard-code trong tool.

## Tools

| Tool | Version | Input | Output |
|---|---:|---|---|
| `search_logs` | 1.0.0 | `keyword`, `filename="app.log"` | Danh sách dòng log dạng chuỗi; giữ lại cho client cũ |
| `search_logs_v2` | 2.0.0 | `keyword`, `filename="app.log"`, `limit=20` | Kết quả có cấu trúc gồm metadata và các dòng khớp |
| `get_recent_errors` | 1.0.0 | `limit=10`, `filename="app.log"` | Các lỗi `ERROR` mới nhất |

Server chỉ cho phép đọc file `.log` bên trong thư mục `data`, tránh truy cập file tùy ý bên ngoài phạm vi được cấp.

## Cài đặt

Yêu cầu Python 3.12+ và `uv`:

```powershell
cd my-mcp-server
uv sync
```

## Bài 1 — Chạy local qua stdio

```powershell
uv run python server.py --transport stdio
```

### Đăng ký với Codex

Repository đã có `.codex/config.toml` để Codex tự nhận project-scoped server sau khi người dùng tin cậy project. Có thể đăng ký thủ công bằng Codex CLI:

```powershell
codex mcp add personal-log-tools -- uv --directory .\my-mcp-server run python server.py --transport stdio
```

Kiểm tra:

```powershell
codex mcp list
codex mcp get personal-log-tools
```

Trong Codex TUI, chạy `/mcp` và xác nhận server có ba tools. Sau đó hỏi bằng ngôn ngữ tự nhiên:

```text
Tìm giúp tôi 2 lỗi ERROR gần nhất trong log ứng dụng.
```

Không cần chỉ định tên tool; mục tiêu là để Codex tự chọn `get_recent_errors` hoặc `search_logs_v2`.

## Bài 2 — Streamable HTTP và Authentication

Sao chép file cấu hình mẫu và thay token bằng chuỗi ngẫu nhiên mạnh:

```powershell
Copy-Item .env.example .env
```

Không commit `.env`. Khởi động server:

```powershell
uv run --env-file .env python server.py --transport http
```

Server chạy tại `http://localhost:8086/mcp`. Mọi MCP request phải có header:

```text
Authorization: Bearer <MCP_AUTH_TOKEN>
```

Chạy bộ kiểm thử ở terminal khác:

```powershell
uv run --env-file .env python test_server.py
```

Bộ test xác nhận:

- Token hợp lệ: kết nối, khám phá và gọi tool thành công.
- Không có token: bị từ chối bằng `401` hoặc `403`.
- Token sai: bị từ chối bằng `401` hoặc `403`.

Để đăng ký HTTP server với Codex, đặt token trong biến môi trường `MCP_AUTH_TOKEN`, sau đó thêm cấu hình sau vào `.codex/config.toml` hoặc `~/.codex/config.toml`:

```toml
[mcp_servers.personal-log-http]
url = "http://localhost:8086/mcp"
bearer_token_env_var = "MCP_AUTH_TOKEN"
```

Không ghi token thật vào README hoặc commit lệnh chứa token vào repository.

## Bài 3 — Versioning và backward compatibility

`search_logs` v1 tiếp tục tồn tại và giữ nguyên input/output để client cũ không bị hỏng. `search_logs_v2` trả kết quả chi tiết hơn và thêm `limit` có giá trị mặc định.

Resource `server://info` công bố:

- Server version.
- Capability hiện tại.
- Version của từng tool.
- Tool deprecated và tool thay thế.

`client.py` đọc `server://info` và danh sách tool trước khi lựa chọn:

```text
Nếu có search_logs_v2:
    dùng search_logs_v2
Nếu không:
    fallback về search_logs
```

Chạy client:

```powershell
uv run --env-file .env python client.py
```

## Cấu trúc

```text
my-mcp-server/
├── data/
│   └── app.log
├── .env.example
├── client.py
├── pyproject.toml
├── README.md
├── server.py
└── test_server.py
```

## Kết quả mong đợi

```text
PASS: missing token rejected
PASS: wrong token rejected
PASS: valid token, v1, v2 and server://info
```

Tham khảo cú pháp đăng ký MCP từ [tài liệu Codex chính thức](https://developers.openai.com/codex/mcp).
