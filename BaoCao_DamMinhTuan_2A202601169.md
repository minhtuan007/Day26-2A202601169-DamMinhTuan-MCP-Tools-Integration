# BÁO CÁO LAB 04 — MCP TOOLS INTEGRATION

## 1. Thông tin học viên

- **Họ và tên:** Đàm Minh Tuấn
- **Mã học viên:** 2A202601169
- **Repository:** `K3-Day26-MCP-Tools-Integration-2A202601169-DamMinhTuan`
- **Chủ đề:** Xây dựng Weather Agent bằng Google ADK và MCP Server

## 2. Mục tiêu bài lab

Bài lab xây dựng một AI agent có khả năng trả lời câu hỏi về thời tiết bằng cách kết hợp:

- Google Gemini làm mô hình ngôn ngữ.
- Google Agent Development Kit (ADK) điều phối agent và vòng lặp function calling.
- Model Context Protocol (MCP) kết nối agent với các công cụ thời tiết.
- FastMCP cung cấp MCP server qua Streamable HTTP.
- WeatherAPI.com cung cấp dữ liệu thời tiết thực tế.

## 3. Kiến trúc hệ thống

```text
Người dùng
    |
    v
ADK Web / Weather Agent
    |
    | Gemini lựa chọn công cụ
    v
MCP Client (McpToolset)
    |
    | Streamable HTTP: localhost:8085/mcp
    v
FastMCP Weather Server
    |
    | REST API
    v
WeatherAPI.com
```

ADK đóng vai trò MCP client. Khi người dùng đặt câu hỏi, Gemini phân tích yêu cầu và lựa chọn công cụ thích hợp. ADK gửi yêu cầu gọi công cụ tới MCP server. MCP server truy vấn WeatherAPI và trả dữ liệu về để Gemini tổng hợp thành câu trả lời cuối.

## 4. Các công cụ MCP

MCP server công bố ba công cụ:

| Công cụ | Chức năng |
|---|---|
| `get_current_weather(city)` | Lấy thời tiết hiện tại của một thành phố |
| `get_forecast(city, days)` | Lấy dự báo thời tiết từ 1 đến 3 ngày |
| `health_check()` | Kiểm tra trạng thái hoạt động của MCP server |

Schema của công cụ được FastMCP tạo tự động từ type hint và docstring của các hàm Python.

## 5. Cấu hình môi trường

### 5.1. MCP server

File `04-lab/mcp-server/.env`:

```dotenv
WEATHERAPI_KEY=your_weatherapi_key_here
PORT=8085
```

Lệnh chạy trên PowerShell:

```powershell
cd 04-lab\mcp-server
$env:PYTHONUTF8 = "1"
uv sync --locked
uv run --env-file .env python weather.py
```

### 5.2. ADK client

File `04-lab/mcp-client/.env`:

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
```

Lệnh chạy trên PowerShell:

```powershell
cd 04-lab\mcp-client
$env:PYTHONUTF8 = "1"
uv sync --locked
uv run --env-file .env adk web
```

Sau khi khởi động, truy cập `http://localhost:8000` và chọn agent `weather_agent`.

Hai file `.env` được khai báo trong `.gitignore`, do đó API key thật không được đưa vào Git.

## 6. Nội dung đã thực hiện

1. Đọc cấu trúc và tài liệu của repository.
2. Cài đặt dependency riêng cho MCP server và ADK client bằng `uv`.
3. Tạo file `.env` cho hai thành phần và bảo đảm chúng không được Git theo dõi.
4. Khởi động FastMCP server tại `http://localhost:8085/mcp`.
5. Kết nối MCP client và khám phá tự động ba công cụ của server.
6. Gọi trực tiếp `health_check`, `get_current_weather` và `get_forecast` qua MCP.
7. Chạy Weather Agent bằng ADK và kiểm tra toàn bộ luồng Gemini → MCP → WeatherAPI.
8. Cập nhật model từ `gemini-2.5-flash` sang `gemini-3.6-flash`.
9. Chuyển kiểm tra dependency từ SDK cũ `google.generativeai` sang `google.genai`.
10. Sửa `verify_setup.py` để kiểm tra MCP server local thay vì Cloud Run URL cũ.
11. Không hiển thị một phần API key trong kết quả của script xác minh.
12. Đồng bộ hướng dẫn trong các file README với cấu hình đang hoạt động.

## 7. Kiểm thử và kết quả

### 7.1. Kiểm tra MCP server

MCP client khám phá thành công các công cụ:

```text
get_current_weather
get_forecast
health_check
```

`health_check` xác nhận MCP server hoạt động bình thường.

### 7.2. Kiểm tra WeatherAPI

Các công cụ thời tiết đã trả dữ liệu thực tế cho Hà Nội, bao gồm:

- Nhiệt độ và nhiệt độ cảm nhận.
- Trạng thái thời tiết.
- Độ ẩm.
- Tốc độ và hướng gió.
- Áp suất, chỉ số UV và tầm nhìn.
- Dự báo thời tiết theo ngày.

### 7.3. Kiểm tra end-to-end

Câu hỏi kiểm thử:

```text
What is the current weather in Hanoi? You must use the available MCP weather tool.
```

Agent đã:

1. Nhận câu hỏi từ người dùng.
2. Kết nối MCP server và lấy schema công cụ.
3. Dùng Gemini lựa chọn `get_current_weather`.
4. Gọi WeatherAPI thông qua MCP server.
5. Nhận kết quả công cụ và tạo câu trả lời thời tiết hoàn chỉnh.

Kết quả này xác nhận toàn bộ hệ thống hoạt động end-to-end.

### 7.4. Script xác minh

Lệnh kiểm tra:

```powershell
uv run --env-file .env python verify_setup.py
```

Các hạng mục đã vượt qua:

- Cấu hình `GOOGLE_API_KEY`.
- Dependency của ADK, Google Gen AI, MCP, FastMCP, dotenv và httpx.
- Cấu trúc package `weather_agent`.
- Khả năng truy cập MCP server local.
- Import agent và xác nhận model `gemini-3.6-flash`.

## 8. Lỗi gặp phải và cách khắc phục

### 8.1. Python không in được emoji trên Windows

- **Hiện tượng:** `UnicodeEncodeError` với encoding `cp1252`.
- **Khắc phục:** đặt biến `$env:PYTHONUTF8 = "1"` trước khi chạy ứng dụng.

### 8.2. Gemini API key bị giới hạn địa chỉ IP

- **Hiện tượng:** Google trả lỗi `403 API_KEY_IP_ADDRESS_BLOCKED`.
- **Khắc phục:** sử dụng API key phù hợp với môi trường chạy hoặc cập nhật IP allowlist trong Google Cloud Console.

### 8.3. Model Gemini cũ không còn khả dụng

- **Hiện tượng:** API trả lỗi `404` đối với `gemini-2.5-flash` cho người dùng mới.
- **Khắc phục:** cập nhật cấu hình agent sang `gemini-3.6-flash`.

### 8.4. Script xác minh dùng Cloud Run URL cũ

- **Hiện tượng:** `verify_setup.py` không kiểm tra server đang chạy local.
- **Khắc phục:** đổi URL thành `http://localhost:8085/mcp` và chấp nhận các mã phản hồi giao thức HTTP hợp lệ của MCP.

### 8.5. Dependency Gemini cũ đã ngừng hỗ trợ

- **Hiện tượng:** `google.generativeai` phát cảnh báo deprecated.
- **Khắc phục:** sử dụng `google.genai`, loại dependency dư thừa và cập nhật `uv.lock`.

## 9. Đánh giá kết quả

Bài lab đã đáp ứng các mục tiêu chính:

- MCP server hoạt động qua Streamable HTTP.
- Agent khám phá công cụ tại runtime, không cần khai báo schema thủ công.
- Gemini lựa chọn và gọi công cụ thông qua ADK.
- WeatherAPI cung cấp dữ liệu thời tiết thực tế.
- Luồng end-to-end đã được kiểm thử thành công.
- API key được tách khỏi source code và không được commit.
- Tài liệu, dependency và script xác minh đã được đồng bộ với môi trường hiện hành.

## 10. Kết luận

Qua bài lab, học viên đã triển khai thành công một ứng dụng AI sử dụng MCP để tách logic công cụ khỏi agent. Kiến trúc này giúp MCP server có thể được tái sử dụng bởi nhiều client, trong khi ADK tự động xử lý quá trình khám phá công cụ, function calling và tổng hợp câu trả lời bằng Gemini.

**Học viên thực hiện:** Đàm Minh Tuấn — `2A202601169`

## 11. Bài tập chính — MCP Server cho công việc cá nhân

Sau khi đối chiếu yêu cầu nộp chính thức, repository được bổ sung `my-mcp-server/` cho công việc phân tích log hằng ngày.

### Use case

- Công việc thủ công: mở log, tìm các dòng `ERROR` và xác định lỗi mới nhất.
- Input: filename, keyword và limit.
- Output: dòng log thật cùng line number, timestamp, level và message.
- Dữ liệu được đọc từ `my-mcp-server/data/app.log`, không hard-code trong tool.

Hai chức năng chính là tìm log và lấy lỗi gần nhất. Server công bố ba tool vì `search_logs` v1 được giữ lại khi bổ sung v2:

- `search_logs`: v1 cho client cũ.
- `search_logs_v2`: v2 trả dữ liệu có cấu trúc.
- `get_recent_errors`: trả các lỗi gần nhất.

### Tích hợp Codex

Repository có `.codex/config.toml` cho project-scoped MCP server. Server cũng đã được đăng ký và xác minh bằng Codex CLI.

Câu hỏi tự nhiên đã kiểm thử:

```text
Hãy tìm giúp tôi 2 lỗi ERROR gần nhất trong log ứng dụng.
```

Codex tự chọn `personal-log-tools/get_recent_errors` và trả đúng:

1. `2026-08-28 08:18:44` — Worker queue processing timeout.
2. `2026-08-28 08:12:55` — Payment ORD-1024 failed validation.

Codex không được yêu cầu gọi tool theo tên và không dùng shell hoặc đọc file trực tiếp trong phép thử này.

## 12. Authentication trên server cá nhân

Server hỗ trợ `--transport http`, bind `0.0.0.0` và dùng `TokenVerifier` kiểm tra bearer token từ biến môi trường `MCP_AUTH_TOKEN`.

Integration tests đã xác nhận:

```text
PASS: missing token rejected
PASS: wrong token rejected
PASS: valid token, v1, v2 and server://info
```

Token thiếu hoặc sai nhận HTTP `401/403`; token đúng có thể initialize session, khám phá và gọi tool. Token kiểm thử chỉ tồn tại trong biến môi trường và không được commit.

## 13. Versioning và backward compatibility trên server cá nhân

- `search_logs` v1 vẫn hoạt động với output cũ là danh sách chuỗi.
- `search_logs_v2` bổ sung output có cấu trúc và tham số `limit` có default.
- `server://info` công bố server version `2.0.0`, capabilities, tool version, trạng thái deprecated và replacement.
- `client.py` đọc metadata và tool discovery; ưu tiên v2, fallback về v1 nếu v2 không có.
- Integration test gọi được đồng thời v1 và v2, chứng minh client cũ không bị hỏng.

## 14. Checklist theo đề chính thức

### Bài dễ

- [x] MCP Server khởi động được.
- [x] Có ít nhất 1-2 chức năng tool tự xây.
- [x] Tool giải quyết công việc phân tích log thực tế.
- [x] Tool đọc dữ liệu file, không trả text hard-code vô nghĩa.
- [x] Codex nhận ra MCP Server và tools.
- [x] Codex tự gọi tool từ câu hỏi tự nhiên.
- [x] Tool nhận đúng arguments và trả dữ liệu đúng.

### Bài trung bình

- [x] Server chạy bằng Streamable HTTP.
- [x] Client kết nối qua HTTP.
- [x] Authentication được enforce bằng `TokenVerifier`.
- [x] Token hợp lệ gọi được tool.
- [x] Token thiếu và token sai bị từ chối.
- [ ] Chưa kiểm thử từ một máy khác trong LAN; đây là mục tùy điều kiện.

### Bài khó

- [x] Có thay đổi thật từ output v1 sang structured output v2.
- [x] Client cũ vẫn gọi được tool v1.
- [x] Client mới dùng capability v2.
- [x] Có resource `server://info`.
- [x] Resource chứa metadata và version.
- [x] Client đọc metadata/tool discovery trước khi chọn tool.
