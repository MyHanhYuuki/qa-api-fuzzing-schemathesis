# Pipeline fuzz API và kiểm thử dựa trên thuộc tính (pipeline-api-fuzzing-schemathesis)

Các bước, agent, cổng duyệt và điều kiện xong của pipeline fuzz API theo đặc tả OpenAPI bằng Schemathesis, kèm thuộc tính nghiệp vụ bằng Hypothesis.

- **Agent tham gia**: test-design, test-impl, script-gen-schemathesis, executor-schemathesis, bug-reporter, qa-reviewer, project-manager + lệnh `/qa-orchestrator`
- **Bước**: `[0a]`, `[0]` → `[9]`; HITL #0 → #3, commit / push
- **Mã topic**: `FZ-nn` (quy tắc), `LFZ-nn` (bài học)
- **Tác động lên đích**: có (fuzz ghi, xoá dữ liệu); đích chỉ cục bộ
- **Nguyên tắc chung**: [pipeline-principles-core.md](pipeline-principles-core.md)

## Quy ước

- Câu không gắn nhãn là quy tắc của kit đã chốt (quyết định chủ kit 47) hoặc luật chung của core; câu từ nguồn O hay ý của kit chưa chạy ở đồ án thật gắn nhãn cuối câu `(Khuyến nghị; <nguồn>)`.
- **Số bước** theo khung chung ([pipeline-principles-core.md](pipeline-principles-core.md) mục 10); topic không có bước phụ. Bước `[5]` là vòng sửa testware của script-gen-schemathesis (không có healer).
- Lệnh, thư mục là của code mẫu ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 2, 4). Hệ thống mẫu là Toolshop (practice-software-testing, release 2.5) chạy bằng ảnh Docker ghim digest, hai bản `sprint5-with-bugs` và `sprint5`; tên operation, tài khoản, số đo là "Ví dụ (Toolshop)".
- Topic không có topic nền: không copy Playwright, quy tắc `PW-nn` hay code mẫu web; quy tắc cần dùng đã viết lại trong `rules-api-fuzzing-schemathesis.md`.
- "Lần thăm dò" là lần thử môi trường của topic ngày 2026-12-24 (K, ý của kit): hai bản Toolshop song song, Schemathesis 4.36.5 bằng ảnh ghim digest, Hypothesis 6.178.0 trên Python 3.12, bốn đối chứng âm, các đường báo đạt sai.
- "Chữ ký" là cặp (mã ST của check, operation `METHOD /path`) đọc từ báo cáo JSON của Schemathesis; đơn vị của triage, so nháp / chính thức và so hai bản.
- Mức phát hiện của review viết bằng chữ (Nghiêm trọng, Lớn, Nhỏ, Nghi ngờ); severity của bug (Critical / High / Medium / Low) là thang khác.
- **Hình khối trong sơ đồ**: chữ nhật = agent, script, dịch vụ; bo tròn = qa-reviewer; hình thoi = cổng của người; lục giác = rẽ nhánh do orchestrator hay script quyết; hình bình hành = file.

## 1. Tóm tắt; vai trò và mục tiêu của AI

Pipeline gồm agent `intake` ở `[0a]`, 5 agent theo bước (test-design, test-impl, script-gen-schemathesis, executor-schemathesis, bug-reporter), qa-reviewer soát sau mỗi bước, project-manager soát cấp dự án lúc mở đồ án và cuối đợt, và lệnh `/qa-orchestrator`; agent chỉ trao đổi qua file trong `qa-runs/<feature>/`.

Khác topic web ở sáu chỗ:

1. Test basis có hai lớp: đặc tả OpenAPI của bản đang chạy (Schemathesis kiểm theo đặc tả trên mọi operation trong phạm vi) và requirement mô phỏng cùng câu trả lời `Qn` (oracle của thuộc tính `PR-n`). Đặc tả không phải oracle tuyệt đối: lệch đặc tả là câu hỏi (FZ-14).
2. Đầu vào do công cụ sinh: Schemathesis sinh request hợp lệ và không hợp lệ theo đặc tả, Hypothesis sinh dữ liệu cho thuộc tính và thu nhỏ ca sai về ví dụ tối giản; người không viết từng ca (FZ-07, FZ-10).
3. Phát hiện gom theo chữ ký, mỗi chữ ký có một dòng triage xếp năm loại (mục 6.3); lần chạy chỉ `passed` khi mọi chữ ký trong phạm vi triage (lần chạy vai `triage`, mục 6.1) đã có dòng triage (FZ-14).
4. Tất định là điều kiện, không phải giả định: cùng digest, cùng file đặc tả, cùng seed, cùng `-n`, `--workers 1`, cùng tài khoản, CSDL vừa seed và cache vừa xoá (FZ-04, FZ-07).
5. Phạm vi "tách hai bản" (quyết định chủ kit 47): triage trên `sprint5-with-bugs`, thuộc tính giỏ hàng và khảo sát giỏ hàng trên `sprint5` vì bản with-bugs không có `/carts`; so hai bản là bằng chứng phụ (mục 4, "Hai bản").
6. Không có trình duyệt, không có MCP: khám phá bằng đặc tả đã tải và request `GET` tới đích đã duyệt.

### Vai trò và mục tiêu

Vai của AI: **QA API kiêm Automation Engineer** (nắm tài liệu Schemathesis về check, pha, xác thực, báo cáo; tài liệu Hypothesis về chiến lược, settings, state machine). Mục tiêu của một feature:

1. Phạm vi operation, tài khoản, seed, `-n` đã duyệt; thuộc tính có oracle từ requirement và câu trả lời; test case truy vết được tới AC, operation và `PR-n`.
2. Một lần Schemathesis chính thức trên mỗi bản theo đúng cấu hình đã duyệt; mọi chữ ký trong phạm vi triage có dòng triage; thuộc tính xanh hay đỏ có ví dụ thu nhỏ; đối chứng âm đã đỏ đúng chỗ.
3. Kết luận từ một lần chạy chính thức hợp lệ (cổng đã chốt, CSDL vừa seed, báo cáo đã che token, hồ sơ đủ); bug tái hiện được bằng `curl` tối thiểu nhắm `127.0.0.1`.

Phạm vi:

- Operation REST của một feature theo danh sách đã duyệt (bản mẫu: 20 operation danh mục `products`, `brands`, `categories` của with-bugs; giỏ hàng trên sprint5).
- Kiểm theo đặc tả: không 5xx, mã trạng thái có khai báo, thân đúng schema, request sai bị từ chối, request đúng được nhận, xác thực không bị bỏ qua.
- Thuộc tính nghiệp vụ `PR-n` đã duyệt ở HITL #2 (bộ mẫu: PR-1, PR-2 trên with-bugs, PR-5 trên sprint5; mục 4 bước 2).

Ngoài phạm vi: tải và hiệu năng (topic `performance-k6`), kiểm thử bảo mật chủ động (topic `security-web-api`), giao diện, route ngoài đặc tả, hệ thống thật hay dùng chung, bản công khai của hệ thống mẫu.

## 2. Sơ đồ luồng

### 2.1 Luồng chính

Sơ đồ cho thấy thứ tự bước, cổng của người và vòng sửa testware.

```mermaid
flowchart TD
    IN["[0a] intake"]
    H0{"HITL #0<br/>đích, bản ghim, phạm vi,<br/>tài khoản, seed, -n"}
    S0["[0] dựng dự án<br/>tải đặc tả, dựng hai bản"]
    TD["[1] test-design<br/>câu hỏi, thuộc tính nháp"]
    H1{"HITL #1<br/>câu trả lời, thuộc tính PR-n"}
    TI["[2] test-impl<br/>TC, fuzz-plan, scope.json"]
    H2{"HITL #2<br/>cấu hình fuzz, NC, ngưỡng"}
    SG["[3] script-gen-schemathesis<br/>lần nháp, triage nháp, NC đỏ"]
    LR{{"Luật trước lần<br/>chạy chính thức"}}
    EX["[4] executor-schemathesis<br/>một lần chính thức"]
    FX["[5] script-gen-schemathesis<br/>sửa testware"]
    H3{"HITL #3<br/>bug, spec-drift"}
    BR["[6] bug-reporter<br/>curl tái hiện"]
    RT["[7] RTM"]
    RV(["[8] review cuối"])
    CM{"Commit / push"}
    IN --> H0
    H0 -- "duyệt" --> S0
    S0 --> TD --> H1 --> TI --> H2 --> SG --> LR
    LR -- "không còn Nghiêm trọng / Lớn" --> EX
    EX -. "test-issue" .-> FX
    FX -. "nháp lại" .-> EX
    EX -- "real-bug, spec-drift" --> H3 --> BR --> RT
    EX -- "không có bug" --> RT
    RT --> RV --> CM

    classDef agent fill:#E1F5EE,stroke:#1D9E75,color:#1b1b1b
    classDef review fill:#E8E6FA,stroke:#6a5fc9,color:#1b1b1b
    classDef human fill:#FAEEDA,stroke:#BA7517,color:#1b1b1b
    classDef file fill:#FAECE7,stroke:#D85A30,color:#1b1b1b
    class IN,S0,TD,TI,SG,EX,FX,BR,RT,LR agent
    class RV review
    class H0,H1,H2,H3,CM human
```

Đọc sơ đồ:

- Không request nào tới hệ thống trước dòng `Chốt HITL #0` (C-47); `run_tests.py --official` kiểm lại ba nhãn `Chốt HITL #0`, `#1`, `#2` trước khi chạy (mục 5.1).
- Cổng nào được ủy quyền thì review khởi động của project-manager nên có trước lần chính thức (FZ-18; mục 5.2). (Khuyến nghị; C bài học 12)
- Vòng sửa testware tối đa 2 vòng mỗi TC ([pipeline-principles-core.md](pipeline-principles-core.md) mục 12.4); qa-reviewer soát sau mỗi bước, sơ đồ không vẽ để gọn.
- Lần chạy `run-error` hay `invalid-env` không chấm gì; xử lý nguyên nhân rồi chạy lần mới (mục 6.1).

### 2.2 Thứ tự của lần chạy chính thức

Sơ đồ cho thấy `run_tests.py --official` đi qua ba phần trên mỗi bản theo thứ tự cố định.

```mermaid
sequenceDiagram
    participant RT as run_tests.py
    participant SK as stack.py
    participant PY as pytest + Hypothesis
    participant ST as Schemathesis (ảnh ghim)
    participant CF as check_fuzz.py
    participant NC as đối chứng âm
    RT->>RT: kiểm cổng, cây sạch, scope.json, đích, SHA-256
    RT->>SK: digest từng container, SHA-256 của GET /docs
    loop mỗi bản: with-bugs rồi sprint5
        RT->>SK: seed (migrate:fresh --seed, cache:clear)
        RT->>PY: properties, profile official, số test thu khớp
        RT->>SK: seed lại
        RT->>ST: seed, -n, --checks all, bốn pha, --workers 1, regex phạm vi
        ST-->>RT: report.json, junit, vcr vào thư mục mới rỗng
        RT->>RT: redact.py che JWT
        RT->>CF: FG-01 → FG-17, triage
        RT->>NC: mỗi NC: seed, lần đối chứng, lần phá cùng seed
        RT->>RT: gỡ proxy NC-2 (cả khi lỗi)
    end
    RT->>RT: ghi run-results/run-UTC.json, kết cục, mã thoát
```

Đọc sơ đồ:

- Thứ tự và điều kiện từng bước là hợp đồng của `run_tests.py` ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4); kết cục và mã thoát ở mục 6.1.
- Seed lại ngay trước mỗi phần và mỗi NC: fuzz bằng tài khoản quản trị sửa, xoá dữ liệu, và cache phản hồi `GET` của hệ thống mẫu giữ id cũ sau seed nếu không xoá (FZ-04; LFZ-02).
- Mã thoát của Schemathesis không là kết cục: bản with-bugs luôn thoát 1 vì có lỗi thật; kết cục do `run_tests.py` quyết từ báo cáo JSON và triage (FZ-16).

### 2.3 Hai bản của hệ thống mẫu: phần nào chạy ở đâu

Sơ đồ cho thấy phạm vi "tách hai bản" của bộ mẫu theo quyết định chủ kit 47: phần triage, phần giỏ hàng và phép so hai bản.

```mermaid
flowchart LR
    subgraph WB["sprint5-with-bugs :8091"]
        WST["Schemathesis vai triage<br/>20 operation danh mục"]
        WPR["PR-1, PR-2"]
    end
    subgraph CL["sprint5 :8092"]
        CST["Schemathesis vai reference<br/>19 operation chung + giỏ hàng: khảo sát"]
        CPR["PR-5: giỏ hàng (state machine)"]
    end
    TR[/"triage.md<br/>chữ ký, loại, bản"/]
    EV[/"hồ sơ lần chạy, diff-versions.md<br/>bằng chứng đối chiếu, khảo sát"/]
    DV{{"diff_versions.py<br/>giao 19 operation"}}
    WST -- "mỗi chữ ký một dòng" --> TR
    CST -- "liệt kê, không cần dòng triage" --> EV
    WST --> DV
    CST --> DV
    DV -- "cột bản: bằng chứng phụ" --> TR
    DV --> EV

    classDef agent fill:#E1F5EE,stroke:#1D9E75,color:#1b1b1b
    classDef review fill:#E8E6FA,stroke:#6a5fc9,color:#1b1b1b
    classDef human fill:#FAEEDA,stroke:#BA7517,color:#1b1b1b
    classDef file fill:#FAECE7,stroke:#D85A30,color:#1b1b1b
    class WST,WPR,CST,CPR,DV agent
    class TR,EV file
```

Đọc sơ đồ:

- Bản with-bugs không có giỏ hàng (không có `/carts` trong đặc tả lẫn route; lần thăm dò), nên PR-5 và khảo sát giỏ hàng chỉ chạy trên sprint5; không có đối chiếu khác biệt cho giỏ hàng (quyết định chủ kit 47).
- Thuộc tính của bộ mẫu: PR-1, PR-2 chỉ chạy trên with-bugs, PR-5 chỉ trên sprint5 (`test-cases.csv` cột `version`, mục `properties` của `fuzz/scope.json`). PR-3, PR-4, PR-6 ở bước 2 là ví dụ đồ án có thể thêm, không có trong code mẫu; bản chạy chốt ở HITL #2.
- With-bugs không chạy PR-5; nếu PR-5 vẫn bị chọn và skip trên with-bugs thì đó là "không kết luận" (`incomplete`), không phải xanh (FZ-12; FG-13).
- Chỉ lần chạy vai `triage` (with-bugs) cần một dòng `triage.md` cho mỗi chữ ký; chữ ký của lần chạy vai `reference` (sprint5) và của operation khảo sát được ghi ở hồ sơ lần chạy, `diff-versions.md` và báo cáo hoàn tất như bằng chứng đối chiếu hay khảo sát (mục 6.1).
- So hai bản chỉ trên giao các operation có ở cả hai đặc tả (19 ở bản mẫu); kết quả ghi vào cột "bản" của triage, không đổi kết cục (FZ-15).

## 3. Agent tham gia và bảng vai

Bảng này là danh sách agent phải copy sang đồ án, cùng agent `intake` luôn copy. Việc chi tiết ở file agent (`.claude/agents/<tên>.md`); thẻ bước ở mục 4 nêu phần riêng của topic cho agent chung.

| Bước | Agent | Vào | Ra | Kiểm trước khi giao | Không được |
|---|---|---|---|---|---|
| 0a | intake | lời yêu cầu, tài liệu | `intake.md`, `q-and-a.md` mục "Tiếp nhận" | Đích dạng `host:cổng` cục bộ; ảnh có tag và digest; đặc tả có URL ghim commit, giấy phép; phạm vi operation, tài khoản, seed, `-n` | Gửi request tới hệ thống, chép mật khẩu |
| 1 | test-design | requirement, `intake.md`, đặc tả đã tải | `spec-review.md` (operation, schema, hành vi quan sát `O-xx`), `viewpoint.csv`, `fuzz-plan.md` mục phạm vi và thuộc tính nháp, `q-and-a.md` | Mỗi thuộc tính có nguồn ở requirement hay câu hỏi; lệch giữa đặc tả, requirement và hành vi quan sát thành câu hỏi | Ghi vào hệ thống; tự chốt lệch là bug |
| 2 | test-impl | câu trả lời đã duyệt, `viewpoint.csv` | `test-cases.csv`, `fuzz-plan.md` đủ (PR, NC, cấu hình, ngưỡng), `fuzz/scope.json` | Mỗi operation trong phạm vi và mỗi PR có ≥ 1 TC; mỗi NC có tập chữ ký mong đợi; ngưỡng FG-05 có số | Lấy kết quả chạy làm oracle |
| 3 | script-gen-schemathesis | TC, `fuzz-plan.md`, `scope.json` đã duyệt | `tests/properties/<feature>/`, `tests/negative-controls/<feature>/`; triage nháp; ghi chép lần nháp | Test đơn vị, `check_fuzz.py`, `check_docs.py` 0 lỗi; lần nháp: NC đỏ đúng chỗ, mọi chữ ký trong phạm vi triage có dòng triage nháp | Chạy `--official`; sửa đặc tả đã tải; đổi oracle, phạm vi, cấu hình đã duyệt |
| 4 | executor-schemathesis | test, phạm vi do orchestrator giao | `run-results/run-<UTC>.json`, `schemathesis-report/<feature>/`, mục mới của `triage.md` | Ba nhãn cổng; review khởi động PM khi có cổng ủy quyền; CSDL vừa seed; số test thu khớp; báo cáo đã che | Sửa test, cấu hình, triage nháp; viết bug report |
| 5 | script-gen-schemathesis | TC `test-issue` | testware đã sửa, mục "Sửa testware" của `triage.md` | Lần nháp lại; `check_fuzz.py` 0 lỗi | Đổi oracle, bỏ NC, bỏ check hay pha |
| 6 | bug-reporter | bug đã duyệt ở HITL #3 | `defects.md`, bằng chứng tái hiện | Tái hiện ≥ 2 lần bằng `curl` từ `repro.py` trên bản vừa seed | Đổi severity đã duyệt |
| 7 | orchestrator | `test-cases.csv`, `run-results/`, `triage.md`, `defects.md` | `rtm.md` (`python scripts/build_rtm.py <feature>`) | Không TC nào "đạt" khi không có lần chạy chính thức hợp lệ | Làm RTM bằng tay |
| sau mỗi bước, 8, 9 | qa-reviewer | đầu ra của bước | `reviews/review-<bước>.md` | Họ chung và họ `CK-FZ` | Sửa file của bước khác |
| mở đồ án, 9 | project-manager | kế hoạch test, cổng ủy quyền, báo cáo | `reviews/pm/<yyyymmdd>-<chủ đề>.md` (`kickoff` khi có cổng ủy quyền, FZ-18) | Phạm vi, rủi ro dự án, quyết định ủy quyền, nhất quán tài liệu | Sửa file của bước |

- Topic không có healer: lỗi testware về script-gen-schemathesis, tối đa 2 vòng mỗi TC ([pipeline-principles-core.md](pipeline-principles-core.md) mục 12.4).
- Gợi ý model theo loại việc: [pipeline-principles-core.md](pipeline-principles-core.md) mục 1.2.

## 4. Các bước

Mỗi bước gọi qa-reviewer sau khi xong, theo [pipeline-principles-core.md](pipeline-principles-core.md) mục 4; máy kiểm của topic (`python scripts/check_docs.py`, `python scripts/check_fuzz.py`) chạy trước mỗi lượt soát. Lệnh Python chạy bằng Python của `.venv` ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 3).

### Bước 0a: intake → HITL #0

| Trường | Nội dung |
|---|---|
| Agent | intake (luật cổng: [pipeline-principles-core.md](pipeline-principles-core.md) mục 3.2; khung: [template-intake-core.md](template-intake-core.md)) |
| Đầu ra | `intake.md`, `q-and-a.md` mục "Tiếp nhận"; mục đích và nguồn của `intake.md` theo [setup-env-api-fuzzing-schemathesis.md](setup-env-api-fuzzing-schemathesis.md) mục 1, 2 |
| Orchestrator kiểm | Đích chỉ loopback (`localhost`, `127.0.0.1`, `[::1]`); tên dịch vụ Docker chỉ dùng bên trong compose, không là đích của script; ảnh có tag và digest; đặc tả có URL ghim commit, SHA-256, giấy phép; phạm vi là danh sách operation (method + path) theo từng bản; tài khoản (vai), seed, `-n` |
| Review | `reviews/review-intake.md` (CK-INT) |
| Cổng | HITL #0; feature sau cùng đích, cùng bản ghim, không câu blocking: gộp vào HITL #1 |
| Xong khi | `intake.md` có `Chốt HITL #0`; đích vào `qa-targets.json` |

- Hai dòng hệ thống được test: repo công khai của hệ thống mẫu để người đọc tham khảo (repo, release, giấy phép) và môi trường chạy test (ảnh ghim digest chạy cục bộ) ([doc-standard-core.md](doc-standard-core.md) mục 15 quy tắc 6).
- Giấy phép của hệ thống mẫu Toolshop là "All rights reserved", chỉ cho xem, sao, chạy với mục đích riêng, nội bộ, phi thương mại: đồ án chỉ chạy cục bộ, không host, không chép mã; chỉ công bố test và kết quả (FZ-03).

### Bước 0: Dựng dự án

| Trường | Nội dung |
|---|---|
| Việc | Copy kit; tạo `.venv` từ `requirements.lock`; tải, kiểm đặc tả ghim; dựng hai bản bằng `docker-compose.yml` (ảnh ghim digest, cổng `127.0.0.1`, nginx chính thức); chỉnh code mẫu theo [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 6 |
| Biến môi trường | `TS_EMAIL`, `TS_PASSWORD` bắt buộc, đặt ở dòng lệnh trước smoke (tài khoản quản trị demo, [setup-env-api-fuzzing-schemathesis.md](setup-env-api-fuzzing-schemathesis.md) mục 3; thiếu thì `run_tests.py` thoát 2); `TS_DB_*` tự sinh ngẫu nhiên khi chưa đặt |
| Lệnh | `python scripts/fetch_sources.py`; `python scripts/stack.py up --version=both`; `python scripts/stack.py seed`; hai máy kiểm; test đơn vị; smoke lần nháp của feature mẫu `example` (`python scripts/run_tests.py example --draft`; tooling mục 3, 4) |
| Review | Bước 0 không có lượt soát riêng: CK-FZ-19 (đích, cổng, digest, nguồn ghim, giấy phép) soát ở lượt của bước 1 (`reviews/review-test-design.md`) |
| Xong khi | SHA-256 khớp; `stack.py up` thoát 0 (digest từng container, cổng chỉ `127.0.0.1`, healthy, SHA-256 của `GET /docs` khớp `sut/sources.json`); lần nháp feature mẫu có kết cục hợp lệ, NC của bộ mẫu đỏ đúng chỗ; một host ngoài `qa-targets.json` bị từ chối; máy kiểm 0 lỗi |

- Ca kiểm âm của bước 0: trong một bản sao tạm của đồ án, sửa một ký tự SHA-256 ở `sut/sources.json` thì `fetch_sources.py` thoát 1, xoá file tạm, in đủ 64 ký tự của cả hai giá trị (FZ-03).
- Lần thăm dò: `compose up -d --wait` mỗi bản 12 giây khi ảnh có sẵn; seed 4 giây (with-bugs), 9 giây (sprint5); hai bản cùng lúc khoảng 430 MiB sau khởi động, 650 MiB sau fuzz; tải mới trên máy sạch khoảng 340 MB. `uv pip install --require-hashes` 14 giây. (Khuyến nghị; K lần thăm dò 2026-12-24)
- Ảnh web của hệ thống mẫu chỉ có arm64: trên máy amd64 chạy bằng giả lập, trên runner CI cần QEMU; compose của code mẫu dùng nginx chính thức với cấu hình fastcgi tự viết, kết quả fuzz giống hệt (42 = 42 chữ ký ở lần thăm dò) (FZ-02; LFZ-01).

### Bước 1: test-design → HITL #1

| Trường | Nội dung |
|---|---|
| Hoạt động ISTQB | Phân tích test (CTFL v4.0.1 mục 1.4.1) |
| Đầu ra | `spec-review.md` (operation trong phạm vi, schema yêu cầu và phản hồi, `security`, hành vi quan sát `O-xx`), `viewpoint.csv`, `fuzz-plan.md` mục 1 → 3 theo [template-fuzz-plan-api-fuzzing-schemathesis.md](template-fuzz-plan-api-fuzzing-schemathesis.md), `q-and-a.md` |
| Khám phá | Đọc đặc tả đã tải (đếm operation, so hai bản); request `GET` tới đích trong `qa-targets.json` sau khi kiểm bằng `scripts/check_target.py`; không `POST`, `PUT`, `DELETE`, không chạy Schemathesis |
| Máy kiểm | `python scripts/check_docs.py` 0 lỗi |
| Orchestrator kiểm | Mỗi thuộc tính có nguồn ở requirement hay câu hỏi `Qn`; mọi lệch giữa đặc tả, requirement và hành vi quan sát thành câu hỏi |
| Review | `reviews/review-test-design.md` (CK-FZ-01, 02, 03, 19) |
| Cổng | HITL #1: người duyệt requirement trả lời câu hỏi, chốt thuộc tính `PR-n` (bộ mẫu: PR-1, PR-2, PR-5) |
| Xong khi | `q-and-a.md` có `Chốt HITL #1` |

Câu hỏi requirement có sẵn từ lần thăm dò (Ví dụ (Toolshop); đồ án hỏi lại trên bản đang test):

- Thêm cùng một sản phẩm vào giỏ hai lần: số lượng **cộng dồn** (quan sát: 2 + 3 → 5) hay gán lại? Mô hình tham chiếu của PR-5 viết theo câu trả lời.
- Tổng tiền giỏ hàng: API không trả trường tổng; tổng tính từ `product.price` × số lượng có trừ `discount_percentage` không, làm tròn thế nào (bao nhiêu chữ số, làm tròn từng dòng hay tổng)? Bất biến tổng tiền của PR-5 viết theo câu trả lời.
- Vai nào là đối tượng của fuzz: quản trị (phủ được operation có `security`, ghi và xoá dữ liệu) hay khách hàng (operation quản trị chỉ nhận 401, Schemathesis cảnh báo "returned only 401/403")?
- `GET /products?between=&sort=0` trả 500 trên cả hai bản: tham số rỗng phải bị từ chối bằng 4xx hay bỏ qua?
- `POST /brands` với slug trùng trả 409 mà thân khớp nhiều nhánh `oneOf` của đặc tả: đặc tả sai hay phản hồi sai?
- Đặc tả sprint5 (OpenAPI 3.2.0) khai 7 operation `QUERY` mà ứng dụng không có route, mọi lần đều 500 hay 415: lệch đặc tả của bản sạch, có loại khỏi phạm vi không?
- `TRACE` và method không khai báo trả 405 không có header `Allow`: requirement có đòi `Allow` không; không đòi thì gộp thành `noise` và có loại `unsupported_method` không (mục 6.3)?
- Tìm kiếm (khi đồ án thêm PR-6): so từ khoá không phân biệt hoa thường, theo tên hay cả mô tả?

- Hành vi quan sát lệch đặc tả hay requirement là quan sát `O-xx` và câu hỏi, không phải bug, cho tới khi người duyệt trả lời (C-09; FZ-14).
- Bảng phủ: operation × loại kiểm (5xx, mã trạng thái, schema phản hồi, dữ liệu sai bị từ chối, dữ liệu đúng được nhận, xác thực, thuộc tính); ô ngoài phạm vi ghi lý do (quyết định chủ kit 36; CK-FZ-03).
- Route ngoài đặc tả có hành vi đáng ngờ (ví dụ (Toolshop): with-bugs mở `GET /logs/laravel.log`) ghi vào mục "Ứng viên bug ngoài phạm vi" của `fuzz-plan.md`, không fuzz, không ghi là cải tiến. (Khuyến nghị; K lần thăm dò; LCDC-17)

### Bước 2: test-impl → HITL #2

| Trường | Nội dung |
|---|---|
| Đầu ra | `test-cases.csv` (khuôn ở [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 5); `fuzz-plan.md` đủ: phạm vi từng bản, cấu hình Schemathesis, ngưỡng FG-05, thuộc tính `PR-n` (oracle, settings, bản), NC-1 → NC-4 (chữ ký mong đợi), so hai bản; `fuzz/scope.json` |
| Máy kiểm | `python scripts/check_docs.py` 0 lỗi; `check_fuzz.py` đọc được `scope.json` |
| Orchestrator kiểm | Mỗi operation trong phạm vi và mỗi PR có ≥ 1 TC; mỗi NC ghi tập chữ ký phải xuất hiện (hiệu tập phá − đối chứng) hay ví dụ thu nhỏ mong đợi; mỗi PR có oracle trỏ AC hay `Qn` |
| Review | `reviews/review-test-impl.md` (CK-FZ-04 → 08) |
| Cổng | HITL #2: QA lead duyệt TC, cấu hình fuzz, NC, ngưỡng FG-05 |
| Xong khi | `fuzz-plan.md` có `Chốt HITL #2`; mọi TC có `status` = `approved` |

- Thuộc tính `PR-n` và oracle. Bộ mẫu có PR-1, PR-2 (with-bugs) và PR-5 (sprint5) theo quyết định chủ kit 47; PR-3, PR-4, PR-6 là ví dụ thuộc tính đồ án có thể thêm, không có trong code mẫu, bản chạy chốt ở HITL #2 và ghi ở `fuzz/scope.json`:

| Mã | Thuộc tính | Oracle | Bản |
|---|---|---|---|
| PR-1 | Lọc theo khoảng giá: mọi sản phẩm trả về có giá trong khoảng | Requirement mô phỏng; biên (gồm hay không gồm hai đầu) là câu hỏi | with-bugs (bộ mẫu) |
| PR-2 | Sắp xếp theo giá tăng: giá không giảm trong trang và qua ranh giới trang | Requirement mô phỏng | with-bugs (bộ mẫu) |
| PR-3 | Phân trang: hợp các trang bằng toàn bộ, không trùng, tổng khớp `total` | Requirement mô phỏng | ví dụ đồ án thêm; bản chốt ở HITL #2 |
| PR-4 | `GET` lặp lại trên CSDL không đổi cho cùng kết quả | Bất biến đọc | ví dụ đồ án thêm; bản chốt ở HITL #2 |
| PR-5 | Giỏ hàng (state machine): thêm, đổi số lượng, xoá theo chuỗi sinh; số lượng và tổng tiền luôn khớp mô hình tham chiếu | Câu trả lời hai câu hỏi giỏ hàng ở bước 1 | chỉ sprint5 (bộ mẫu) |
| PR-6 | Tìm kiếm: mọi kết quả chứa từ khoá | Câu trả lời câu hỏi tìm kiếm | ví dụ đồ án thêm; bản chốt ở HITL #2 |

- Oracle của thuộc tính lấy từ requirement và câu trả lời, không từ kết quả lần thăm dò hay lần nháp (FZ-10; C-09).
- Không gian đầu vào nhỏ (ví dụ (Toolshop): 7 brand × 6 trang cho PR-2) thì `max_examples` gần như vét hết: ghi điều này ở `fuzz-plan.md`, không gọi là "đã thử hàng trăm ca". (Khuyến nghị; K lần thăm dò)
- Loại trừ check (vd `--exclude-checks unsupported_method`) chỉ khi câu trả lời đã chốt và ghi ở `fuzz-plan.md`, `scope.json`; máy kiểm so `command` với danh sách loại trừ đã duyệt (FZ-07; FG-09).

### Bước 3: script-gen-schemathesis → luật trước lần chạy chính thức

| Trường | Nội dung |
|---|---|
| Đầu ra | `tests/properties/<feature>/test_pr*.py` (Hypothesis + pytest + httpx), `tests/negative-controls/<feature>/` (`nc1_spec.py`, `nc2_proxy.py`, `test_nc*.py`), `fuzz/hooks.py` khi cần chỉnh; triage nháp (Schemathesis không có thư mục test: lệnh dựng từ `fuzz/scope.json`) |
| Máy kiểm | Test đơn vị của script, `python scripts/check_fuzz.py`, `python scripts/check_docs.py` 0 lỗi |
| Chạy thử | `python scripts/run_tests.py <feature> --draft [--part=properties\|fuzz\|negative] [--version=…]`: mỗi NC đỏ đúng chỗ; mọi chữ ký trong phạm vi triage (mục 6.1) có dòng triage nháp; tối đa 2 lần mỗi TC, liệt kê trong báo cáo giao việc |
| Review | `reviews/review-script-gen.md` (CK-FZ-09 → 15) |
| Cổng | Luật trước lần chạy chính thức (mục 5.2) |
| Xong khi | Luật mục 5.2 cho phép chạy chính thức |

- Hook xác thực đọc `TS_EMAIL`, `TS_PASSWORD` từ biến môi trường, đặt `refresh_interval` nhỏ hơn `expires_in` của bản ngắn nhất (bản mẫu: 240 giây vì sprint5 hết hạn sau 300 giây, mặc định của Schemathesis cũng là 300 giây), in một dòng `[auth] token ok` ra stderr mỗi lần lấy token để máy kiểm đếm (FZ-05; LFZ-07).
- Lệnh Schemathesis do script dựng từ `scope.json`; không truyền tham số tự do (FZ-07; FG-10; LFZ-10).
- Triage nháp ở lần nháp là điều kiện của lần chính thức: lần chính thức chỉ `passed` khi không có chữ ký mới so với triage nháp (mục 6.1).

### Bước 4: executor-schemathesis

| Trường | Nội dung |
|---|---|
| Điều kiện vào | Luật mục 5.2 cho phép; `run_tests.py --official` kiểm lại nhãn cổng, file quyết định đã commit, cây sạch, digest, đặc tả |
| Lệnh | `python scripts/run_tests.py <feature> --official` (đủ ba phần, cả hai bản, một lần) |
| Đầu ra | `run-results/run-<UTC>.json`; `schemathesis-report/<feature>/` của lần chính thức (đã che); mục mới của `triage.md` (kết cục mục 6.1, chữ ký mới, PR, NC, cột bản từ `diff_versions.py`) |
| Review | `reviews/review-executor.md` (CK-FZ-10, 16, 17, 18) |
| Rẽ nhánh | `test-issue` → bước 5; `real-bug`, `spec-drift` → HITL #3; `run-error`, `invalid-env` → tạm dừng (mục 8 của core) |
| Xong khi | Mọi TC tự động hoá có kết quả từ lần chạy chính thức hợp lệ hay lý do; mọi chữ ký trong phạm vi triage (mục 6.1) có dòng triage |

- Một lần chính thức cho mỗi phiên bản code; không chạy lại để lấy lần đẹp (C-49; FZ-16).
- Lần chính thức không dùng `--max-time`: số ca khi đó phụ thuộc tốc độ máy nên không tất định; `--max-time` chỉ cho khảo sát (FZ-07; lần thăm dò).

### Bước 5: script-gen-schemathesis (sửa testware)

- Chỉ TC `test-issue`, tối đa 2 vòng mỗi TC; quá 2 vòng thì `needs-manual-fix`, đưa vào "Cần người dùng quyết" ([pipeline-principles-core.md](pipeline-principles-core.md) mục 12.4).
- Sửa được: tài khoản, dữ liệu mẫu, hook, cấu hình dựng lệnh, code thuộc tính; không đổi oracle, không bỏ NC, không bỏ check hay pha, không thu hẹp phạm vi để lần chạy xanh; thấy hệ thống làm sai thì chuyển `real-bug` hay câu hỏi (C-48).

### Bước 6: bug-reporter

- Tái hiện độc lập: lệnh `curl` do `python scripts/repro.py <feature> <BUG-nn|id ca> [--times=N]` dựng từ cassette VCR (host đổi về `127.0.0.1`, token qua biến `$TS_TOKEN`), trên bản vừa seed, ≥ 2 lần; không dùng `st replay` vì crash file nằm trong container đã gỡ (FZ-17; LFZ-06).
  - Id ca đổi mỗi lần chạy nên `repro.py` tìm bug theo chữ ký: dòng triage → chữ ký → id ca của lần chạy đã công bố.
  - Script chỉ so mã trạng thái, không so thân phản hồi; bug phụ thuộc dữ liệu do fuzz tạo cần ghi thêm bước dựng dữ liệu.
- Thuộc tính đỏ: bug ghi ví dụ thu nhỏ của Hypothesis (id đã chuẩn hoá theo chỉ số danh mục) và chuỗi request tương ứng.
- Bug ghi chữ ký, id ca VCR, bản (with-bugs, sprint5, cả hai), digest ảnh, SHA-256 đặc tả, seed, vài dòng thân phản hồi đã che token.
- Lệch đặc tả khi chưa có câu trả lời là `spec-drift`, không phải bug (FZ-14).
- Review: soát cùng bước 7 ở `reviews/review-defects.md` (CK-FZ-20, CK-FZ-21).

### Bước 7, 8, 9

- RTM bằng `python scripts/build_rtm.py <feature>` ra `rtm.md`: AC → TC → operation / PR / NC → lần chạy chính thức hợp lệ → kết quả → triage → bug.
- TC chỉ "đạt" khi đạt ở lần chạy chính thức hợp lệ của code hiện tại; TC của operation chỉ "đạt" khi NC liên quan đã đỏ đúng chỗ ở cùng lần chạy; TC không có lần chạy hợp lệ ghi "Chưa chạy" (C-05, C-15).
- Review bước 6 + 7: `reviews/review-defects.md` (CK-FZ-20, CK-FZ-21); review cuối `reviews/review-final.md` thêm họ `CK-FZ` (CK-FZ-21 cho `schemathesis-report/` sẽ commit); cổng commit: không đặc tả tải về, không HAR, ndjson, cassette nháp; `schemathesis-report/` chỉ của lần chính thức và đã che token (FZ-05).
- Hoàn tất: báo cáo mở đầu bằng bảng môi trường (ảnh và digest, bản Schemathesis và Hypothesis ở ảnh và ở venv, SHA-256 đặc tả, seed, `-n`).
  - Tiếp theo: bảng phủ operation × loại kiểm, bảng triage theo loại, kết quả PR, NC, so hai bản (ghi là bằng chứng phụ).
  - Cuối: mục "Cải tiến trong tương lai" ([template-test-completion-report-core.md](template-test-completion-report-core.md) mục 9) và mục "Ứng viên bug ngoài phạm vi" (mục 10 của khung, lấy từ `fuzz-plan.md`).

### Đối chứng âm NC-1 → NC-4

Mỗi NC chạy trong tiến trình con, seed lại CSDL, chạy lần đối chứng (không phá) và lần phá cùng seed; chỉ đạt khi đỏ đúng chỗ ghi ở `fuzz-plan.md` (FZ-13). Feature mẫu `example` của code mẫu có đủ bốn NC (`tests/negative-controls/example/`): NC-1, NC-2, NC-3 trên with-bugs, NC-4 trên sprint5; đồ án viết NC cho feature của mình theo cùng khuôn.

| Mã | Phá gì | Phải thấy | Lần thăm dò |
|---|---|---|---|
| NC-1 | Bản sao tạm của đặc tả: schema phản hồi 200 của `GET /products/{productId}` bọc `allOf` thêm một object `required` một trường giả (không sửa schema `$ref` dùng chung); lọc `--include-name` đúng operation, `--checks response_schema_conformance` | Đúng một chữ ký `ST108 GET /products/{productId}` thêm so với lần đối chứng | Đối chứng 0 lỗi; phá: đúng một chữ ký |
| NC-2 | Proxy đột biến (Python, chạy bằng ảnh Schemathesis trong mạng compose) trả 500 cho `GET` khớp `/brands/{id}`, loại path chữ cố định cùng cấp (`/brands/search`) | Hiệu tập chữ ký (phá − đối chứng) bằng đúng `{ST101 GET /brands/{brandId}}` | Bản đầu bắt nhầm `/brands/search` (LFZ-09); bản sửa: đúng một chữ ký |
| NC-3 | Oracle PR-2 đảo chiều (bật bằng biến môi trường của test) | PR-2 đỏ, Hypothesis thu nhỏ về ví dụ ngắn (bản mẫu: `brand=None, page=1`) | Đỏ đúng |
| NC-4 | Mô hình tham chiếu PR-5 sai một quy tắc (gán thay vì cộng dồn) | State machine đỏ, chuỗi tối giản (tạo giỏ → thêm → thêm cùng sản phẩm); chạy lại trên CSDL không đổi cho chuỗi giống hệt | Đỏ đúng, chuỗi giống hệt khi chạy lại (sprint5) |

- NC so với lần đối chứng cùng seed trên CSDL vừa seed, không so với "0 lỗi": bản with-bugs có lỗi thật nền (ví dụ `ST101 PUT /brands/{brandId}`) (FZ-13).
- NC không sửa file đặc tả đã tải ở `sut/downloads/`; sửa bản sao tạm (FZ-03).
- Proxy NC-2 chỉ chạy trong mạng compose, không mở cổng ra máy; gỡ ở cuối kể cả khi lỗi; còn proxy sau lần chạy là `invalid-env` (FZ-13).
- NC-4 chạy trên sprint5 (PR-5 chỉ có ở bản này); thời gian chủ yếu do số bước × số ví dụ × một `GET` kiểm bất biến mỗi bước (lần thăm dò: 84 giây với 30 ví dụ, số bước mặc định 50). `stateful_step_count` ghi ở `fuzz-plan.md`, giống nhau giữa nháp, chính thức và CI. (Khuyến nghị; K lần thăm dò)
- Với state machine, Hypothesis 6.178 in `Failing test case` thay vì `Falsifying example`; phán quyết NC-4 của code mẫu đọc cả hai dạng. (K lần chạy thật của code mẫu 2026-12-25)

### Hai bản: phạm vi và so sánh

- Bản with-bugs: lần chạy Schemathesis vai `triage` trên 20 operation danh mục (chọn bằng một biểu thức `^/(products|brands|categories)`, đúng 20/57 ở lần thăm dò), mọi chữ ký có dòng triage; thuộc tính PR-1, PR-2 (quyết định chủ kit 47).
- Bản sprint5: PR-5 (giỏ hàng, state machine) và khảo sát giỏ hàng; lần chạy Schemathesis vai `reference` trên operation danh mục có ở cả hai bản (cho phép so).
  - Chữ ký của sprint5 và của giỏ hàng là bằng chứng đối chiếu, khảo sát, không cần dòng triage (mục 6.1); ứng viên `real-bug` trong số đó thì đồ án có thể thêm dòng triage và đưa ra HITL #3.
  - Danh sách operation chính xác của sprint5 ghi ở `fuzz/scope.json` và duyệt ở HITL #0.
  - Bộ mẫu chọn sprint5 bằng `include_name`: 19 operation danh mục chung với with-bugs và 6 operation giỏ hàng; sprint5 là lần chạy `reference`, giỏ hàng nằm ở `survey_operations`.
- Ở bản with-bugs của bộ mẫu, `POST /products` chỉ khảo sát (`survey_operations`): id brand, category, ảnh do fuzz sinh không bao giờ tồn tại nên operation không có ca được nhận (FG-06); quyết định ghi ở `fuzz-plan.md`.
- `fuzz/scope.json` ghi vai của mỗi bản trong feature: `triage` (mọi phát hiện cần dòng triage, mọi operation cần ca được nhận) hay `reference` (phát hiện và độ phủ được ghi lại cho `diff_versions.py`); operation chỉ khảo sát ghi ở danh sách khảo sát riêng ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 5).
- Id của sprint5 là ULID sinh mới mỗi lần seed: Schemathesis gần như không đoán trúng id có thật, operation `/{id}` chỉ nhận 404 (lần thăm dò: 8 operation, cảnh báo `missing_test_data`). Operation như vậy trong phạm vi triage làm lần chạy `incomplete` (FZ-09; FG-06).
  - Đồ án chọn và ghi ở `fuzz-plan.md`: cấp id thật cho Schemathesis (dữ liệu mẫu, hook), đặt bản đó vai `reference` hay đưa operation vào danh sách khảo sát, hay loại khỏi phạm vi kèm lý do.
- `diff_versions.py` chỉ so trên giao các operation có ở cả hai đặc tả (19 ở bản mẫu); chữ ký xếp `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được` (operation không có ca được nhận ở một bản). Kết quả là bằng chứng phụ, không phải oracle: phần lớn khác biệt ở lần thăm dò đến từ id số nguyên / ULID và operation chỉ có một bên, không phải lỗi cài sẵn (FZ-15).

## 5. Điểm duyệt của người (HITL)

### 5.1 Bảng cổng

| Điểm | Vị trí | Người quyết | Loại | Người quyết gì | Kết quả ghi vào |
|---|---|---|---|---|---|
| HITL #0 | Sau `[0a]` + review; trước mọi request | Chủ hệ thống hay chủ đồ án | Cổng của người | Đích, ảnh và digest, đặc tả ghim và giấy phép, phạm vi operation từng bản, tài khoản (vai), seed, `-n` | `Chốt HITL #0` ở `intake.md`; `qa-targets.json` |
| Luật đích | Mọi request, mọi lần chạy Schemathesis | orchestrator, script | Luật | Đích trong danh sách; `--url` là đích được phép; bộ dựng lại được | Dừng; HITL #0 bổ sung |
| HITL #1 | Sau `[1]` + review | Người duyệt requirement | Cổng của người | Câu trả lời cho lệch quan sát, quy tắc giỏ hàng, thuộc tính `PR-n` | Nhãn `- **Chốt HITL #1**: <ngày>, <người duyệt>` ở `q-and-a.md` |
| HITL #2 | Sau `[2]` + review | QA lead | Cổng của người | TC, cấu hình fuzz, loại trừ check, NC, ngưỡng FG-05, settings của Hypothesis | `Chốt HITL #2` ở `fuzz-plan.md`; `status` của `test-cases.csv` |
| Luật trước lần chạy chính thức | Sau `[3]` + review | orchestrator; `run_tests.py --official` kiểm | Luật | Còn Nghiêm trọng / Lớn thì chưa chạy; thiếu nhãn cổng, cây bẩn, sai digest, sai đặc tả thì script dừng; cổng ủy quyền thiếu review khởi động PM thì orchestrator báo người duyệt (FZ-18) | `reviews/review-script-gen.md` |
| HITL #3 | Sau `[4]` + review | QA lead (severity); người duyệt requirement cho `spec-drift` | Cổng của người | Bug, severity, câu hỏi lệch đặc tả, quyết định `noise` | Mục "Quyết định HITL #3" của `triage.md`; câu trả lời ở `q-and-a.md` |
| Commit / push | Sau `[8]` | Chủ repo | Cổng của người | Danh sách commit; không đặc tả tải về, không báo cáo chưa che | lịch sử git |

- Ba nhãn `Chốt HITL #0` (`intake.md`), `Chốt HITL #1` (`q-and-a.md`), `Chốt HITL #2` (`fuzz-plan.md`) là mốc máy đọc: `run_tests.py --official` dừng (mã 2) khi một nhãn chưa điền (FZ-16).
- Ủy quyền cổng ghi theo bảng "Cổng ủy quyền" của `q-and-a.md` ([pipeline-principles-core.md](pipeline-principles-core.md) mục 3).

Phiếu HITL #0 của topic thêm:

```
Hệ thống: [repo | release | commit | giấy phép | ảnh:tag@digest từng dịch vụ, từng bản]
Đặc tả: [file | URL ghim commit | SHA-256 | trùng GET /docs của bản đang chạy]
Phạm vi: [bản | biểu thức chọn | danh sách METHOD /path | số operation]
Tài khoản, seed, -n: [vai | tên biến môi trường | seed | -n]
Đích: [host:cổng cục bộ từng bản]
```

### 5.2 Luật trước lần chạy chính thức

- Như [pipeline-principles-core.md](pipeline-principles-core.md) mục 4.3, thay `qa-runs/` và lệnh chạy thử bằng `run-results/` và `--draft`; thêm: `check_fuzz.py` 0 lỗi, mỗi NC đã đỏ đúng chỗ ở lần nháp, mọi chữ ký trong phạm vi triage của lần nháp có dòng triage (mục 6.1), ảnh ghim digest, đặc tả khớp SHA-256.
- Mọi thay đổi code đã xong và đã commit (test, `scripts/`, `fuzz/`, `docker-compose.yml`, `sut/sources.json`); lần chính thức ghi SHA commit trên cây sạch (FZ-16).
- Có cổng nào ghi dạng ủy quyền thì `reviews/pm/<yyyymmdd>-kickoff.md` của project-manager nên có và đã soát quyết định ủy quyền trước lần chính thức; không có thì orchestrator báo người duyệt và ghi lý do bỏ (FZ-18). `run_tests.py` không kiểm file này; orchestrator kiểm bằng tay trước khi giao lần chính thức. (Khuyến nghị; C bài học 12)

## 6. Phân loại kết quả

### 6.1 Kết cục và mã thoát

Kết cục của một lần chạy (`run_tests.py`, lần chính thức ghi ở `qa-runs/<feature>/run-results/run-<UTC>.json`, lần nháp ở `test-results/fuzz-draft/<feature>/run-<UTC>.json`):

| Kết cục | Khi nào | Mã thoát | Hợp lệ |
|---|---|---|---|
| `run-error` | `errors` > 0 hay operation `errored` > 0 (vd lỗi đăng nhập); Schemathesis thoát 2 (0 operation khớp, lỗi cách gọi); báo cáo JSON thiếu, `complete=false` hay `stop_reason` khác `completed`; pytest thu 0 test hay sai số khai; hook không lấy được token; tiến trình con thoát bất thường | 3 | Không |
| `invalid-env` | Sai digest; cổng ngoài `127.0.0.1`; SHA-256 của `GET /docs` khác `sut/sources.json`; CSDL không vừa seed hay cache chưa xoá trước lần chạy; còn proxy NC sau lần chạy; `--url` không phải đích được phép; cảnh báo `base_url_mismatch`, `not_served`, `unmatched_filter` khác rỗng | 3 | Không |
| `failed` | Lần chạy Schemathesis vai `triage` có chữ ký không có dòng ở `triage.md`; thuộc tính PR-n đỏ; đối chứng âm **xanh** hay đỏ sai chỗ | 1 | Có |
| `incomplete` | Operation trong phạm vi `skipped`, accepted = 0 hay có tên trong `missing_test_data`, `missing_auth`, `low_valid_rate`; lần chạy `reference` có `missing_auth` hay mọi operation ngoài khảo sát accepted = 0; pha hay PR bị skip (vd PR-5 trên with-bugs), `todo`; kết quả không tất định x/N | 1 | Có |
| `passed` | Không có `run-error`, `invalid-env`; mọi chữ ký trong phạm vi triage đã có dòng triage (bug, lệch đặc tả, lỗi test, nhiễu, trùng); PR-n xanh; NC đỏ đúng chỗ | 0 | Có |
| (đầu vào sai) | Tham số sai, thiếu file đầu vào; `qa-runs/<feature>/` thiếu; `scope.json` thiếu hay sai; đích ngoài `qa-targets.json`; đặc tả sai SHA-256; thiếu `TS_EMAIL` / `TS_PASSWORD`; lần chính thức thiếu nhãn cổng | 2 | |

- **Phạm vi triage**: chữ ký của lần chạy Schemathesis vai `triage`, trừ operation ở `survey_operations`; `run_tests.py` chỉ đối chiếu nhóm này với `triage.md` (hàm `untriaged` của `scripts/lib/report.py` chỉ được gọi khi `role` = `triage`), thiếu dòng là `failed`.
- Chữ ký của lần chạy vai `reference` (hồ sơ lần chạy, khoá `signatures`) và của operation khảo sát (khoá `survey.findings`) không cần dòng triage; `diff_versions.py` dùng chúng cho cột "Bản", báo cáo hoàn tất liệt kê chúng là bằng chứng đối chiếu hay khảo sát.
- Lần chạy vai `reference` và operation ở `survey_operations` không làm lần chạy `incomplete` vì một operation thiếu ca được nhận (FG-06); nhưng lần chạy vai `reference` thì `incomplete` khi có cảnh báo `missing_auth` cho operation ngoài khảo sát hay khi không operation nào ngoài khảo sát có ca được nhận (FG-03, FG-06; `scripts/lib/report.py`).
- Bản with-bugs luôn có lỗi thật nên Schemathesis luôn thoát 1; mã thoát của Schemathesis không là kết cục. Lỗi thật đã triage là `passed` của lần chạy (testware đúng), còn bug vào `defects.md` (FZ-16).
- Nhiều điều kiện cùng đúng: mỗi phần (`properties`, `fuzz`, `negative`) của mỗi bản cho bốn danh sách lý do; kết cục của cả lần chạy là danh sách đầu tiên khác rỗng theo thứ tự `run-error` → `invalid-env` → `failed` → `incomplete`, cả bốn rỗng là `passed` (`scripts/lib/record.py`).
- RTM chỉ tính lần chính thức hợp lệ (`passed`, `failed`, `incomplete`).

### 6.2 Nhãn phân loại theo nhóm chung

| Nhãn | Nhóm chung ([pipeline-principles-core.md](pipeline-principles-core.md) mục 11) | Nghĩa | Đi tiếp |
|---|---|---|---|
| `real-bug` | Lỗi sản phẩm (ứng viên) | Hệ thống sai so với requirement, câu trả lời hay đặc tả đã chốt là đúng; thuộc tính đỏ | HITL #3 |
| `spec-drift` | Thiếu đặc tả | Hành vi hợp lý nhưng đặc tả nói khác, hay đặc tả mơ hồ | Câu hỏi mới, HITL #3; không gọi là bug khi chưa có câu trả lời |
| `test-issue` | Lỗi testware | Do tài khoản, dữ liệu mẫu, hook, cấu hình, code thuộc tính, NC đỏ sai chỗ | Bước 5 |
| `noise` | (không phải lỗi; quyết định ghi ở HITL #3) | Kiểm mà requirement không đòi | Một dòng gộp; không là bug |
| `duplicate` | (gộp về nhãn của chữ ký đại diện) | Cùng nguyên nhân gốc trên nhiều chữ ký | Ghi danh sách chữ ký gộp |

- Không có nhãn `flaky`: kết quả không tất định ghi x/N và làm lần chạy `incomplete`; lỗi 1/N là ứng viên bug (C-49).
- Lỗi môi trường không là nhãn của chữ ký: lần chạy đó là `invalid-env` hay `run-error`, không chấm gì.
- Oracle của PR viết sai so với câu trả lời đã duyệt là lỗi bộ đo: về test-impl qua HITL #2 thu nhỏ ([pipeline-principles-core.md](pipeline-principles-core.md) mục 3.1), không nới oracle cho khớp (C-48).

### 6.3 Triage theo chữ ký

Đơn vị là chữ ký (mã ST, `METHOD /path`) lấy từ `failures[].operations` của báo cáo JSON; `Stateful tests` là một operation giả, triage riêng theo chuỗi bước trong VCR. Khung `triage.md`: [template-triage-api-fuzzing-schemathesis.md](template-triage-api-fuzzing-schemathesis.md).

| Loại | Dấu hiệu | Xử lý |
|---|---|---|
| `real-bug` | ST101 (5xx) trên dữ liệu hợp lệ hay biên; ST201 nhận dữ liệu sai rõ ràng trái requirement; ST203, ST401 bỏ qua xác thực; vi phạm PR-n | `defects.md` BUG-nn, `curl` từ `repro.py`, severity theo C-16 |
| `spec-drift` | ST103, ST108, ST202 khi hành vi hợp lý nhưng đặc tả khác (vd `oneOf` mơ hồ ở 409; `QUERY` khai mà không có route) | Câu hỏi requirement; vai PM chọn nguồn đúng |
| `test-issue` | 401 vì vai; 404 vì id ngẫu nhiên; 409 vì slug trùng do chính fuzz tạo trước | Sửa testware, ghi nhật ký |
| `noise` | ST204 `TRACE` / method lạ trả 405 không `Allow` khi requirement không đòi | Một dòng gộp cho mọi operation; `--exclude-checks unsupported_method` chỉ khi quyết định đã ghi và máy kiểm biết |
| `duplicate` | Cùng nguyên nhân gốc trên nhiều chữ ký (vd ST101 + ST103 cùng ca 500) | Gộp về chữ ký đại diện |

- Mã ST và check tương ứng (bản 4.36): ST101 `not_a_server_error`, ST103 mã trạng thái không khai báo, ST108 vi phạm schema phản hồi, ST201 `negative_data_rejection`, ST202 `positive_data_acceptance`, ST203 thiếu header bắt buộc mà được nhận, ST204 `unsupported_method`, ST401 `ignored_auth`; `st explain <mã>` giải thích từng mã. (Khuyến nghị; O tài liệu Schemathesis; K lần thăm dò)
- Trần 25 nhóm triage chi tiết; phần còn lại liệt kê theo chữ ký kèm loại (Khuyến nghị; K kế hoạch đồ án).
- Cột bắt buộc của `triage.md`: chữ ký, bản (with-bugs / sprint5 / cả hai / không so được), loại, id ca (VCR), lý do, liên kết BUG / Q.
- Ví dụ (Toolshop), lần thăm dò with-bugs seed 42, n=50: 1 241 ca, 42 chữ ký (ST101 ×7, ST103 ×7, ST108 ×11, ST201 ×7, ST202 ×8, ST203 ×2, ST204 ×2, ST401 ×2), 30–35 giây. Số này minh họa cỡ triage, không phải kỳ vọng.

### 6.4 Cách một lần chạy có thể báo đạt sai

Mỗi dòng là một cách lần chạy ra "đạt" mà không chứng minh gì, và chỗ máy hay cổng bắt cách đó. Ca đỏ của test đơn vị ở `tests/unit/test_false_green.py` (FG-00 là mốc báo cáo sạch, FG-01 → FG-17 theo bảng dưới); cột "Đã thử thật" là lần thăm dò.

| Mã | Cách báo đạt sai | Máy hay cổng bắt bằng | Đã thử thật |
|---|---|---|---|
| FG-01 | 0 operation được chọn | `operations.selected` bằng số operation của `scope.json`, tập chọn (tập testcase của JUnit; sự kiện `LoadingFinished` của ndjson chỉ có số đếm) bằng đúng tập phạm vi; Schemathesis thoát 2 → `run-error` | Có: "No operations matched", thoát 2 |
| FG-02 | Bộ lọc mở rộng ngoài ý (các `--include-*` khác loại gộp bằng HOẶC) | Như FG-01: so tập, không chỉ đếm; một tham số lọc chọn phạm vi | Có: 6 + 32 → 35 (LFZ-04) |
| FG-03 | Xác thực hỏng nên mọi thứ 401 mà "đúng đặc tả" | `errors` = 0, `operations.errored` = 0; stderr có ≥ 1 dòng `[auth] token ok`; `warnings.missing_auth` rỗng; operation có `security` có ca được nhận | Có: sai mật khẩu → 5/6 operation errored; vai khách hàng → "returned only 401/403" |
| FG-04 | Token hết hạn giữa chừng (sprint5: 300 giây) | `refresh_interval` < `expires_in`; `auth.reauth_broke` = false; số dòng `token ok` ≥ thời gian chạy / 240 | Có: 330 giây, 2 lần lấy token, không có đợt 401 (LFZ-07) |
| FG-05 | `-n` hay số ca thực tế quá nhỏ | `command` chứa đúng `-n` của `scope.json`; `test_cases.generated` ≥ ngưỡng ghi ở `scope.json`; mỗi operation trong phạm vi có ca | Có: 1 241 ca với n=50 |
| FG-06 | Operation "đạt" vì chỉ nhận 404 / 4xx | Operation trong phạm vi có `valid_rates` accepted = 0 hay có tên trong `missing_test_data` → `incomplete` | Có: sprint5, 8 operation chỉ 404 |
| FG-07 | Đặc tả không khớp bản đang chạy | SHA-256 đặc tả dùng = SHA-256 của `GET /docs` bản đó = `sut/sources.json`; `not_served`, `base_url_mismatch` rỗng | Có: đặc tả sprint5 chạy vào with-bugs chỉ còn ST204, mọi operation accepted = 0 |
| FG-08 | Seed không ghi hay khác | `seed` của báo cáo = seed của `scope.json` = của hồ sơ lần chạy; profile `official` có `derandomize=True` (settings in vào kết quả) | Có |
| FG-09 | Bỏ bớt check hay pha | `command` có `--checks all` (hay danh sách loại trừ đã duyệt); đủ bốn pha, pha nào `skipped` phải có lý do được chấp nhận ở `scope.json` | Có |
| FG-10 | Tham số trùng làm cấu hình thật khác cấu hình tưởng | Script dựng lệnh từ `scope.json`, cấm tham số tự do; máy kiểm so `command` với lệnh mong đợi | Có (LFZ-10) |
| FG-11 | Dữ liệu bẩn, cache cũ làm kết quả lệch hay mất lỗi | `stack.py seed` (gồm `cache:clear`) ngay trước mỗi lần chạy, ghi thời điểm | Có: cache trả id cũ sau seed (LFZ-02) |
| FG-12 | Baseline nuốt lỗi | Không dùng `--baseline` cho lần chính thức hay so nháp; máy kiểm báo lỗi khi `command` có `--baseline` | Có: baseline đổi đường khám phá (LFZ-05) |
| FG-13 | PR-5 "xanh" vì bị skip trên with-bugs | pytest `skipped` > 0 cho test trong phạm vi → `incomplete`; PR-5 chỉ khai cho sprint5 | Có |
| FG-14 | NC đỏ nhưng sai chỗ (proxy bắt rộng) | NC đạt khi hiệu tập chữ ký (phá − đối chứng) bằng đúng tập mong đợi; NC-3, NC-4 kiểm ví dụ thu nhỏ có trong đầu ra | Có (LFZ-09) |
| FG-15 | Rò JWT qua cassette, HAR (trang lỗi debug in lại header) | `redact.py` che báo cáo sẽ công bố và đầu ra phần pytest (gồm cassette NC-1, NC-2), giải mã cả body `"$base64"` của luồng ndjson, còn token là `run-error`; `check_fuzz.py` quét JWT trên báo cáo sẽ commit; CI chỉ tải hồ sơ `run-*.json` của lần nháp; Gitleaks ở CI | Có: with-bugs 9, sprint5 58 tương tác chứa JWT; sau che còn 0 (LFZ-03) |
| FG-16 | Ví dụ lưu từ lần trước làm lần chính thức khác lần nháp | Profile `official`: `database=None`, `derandomize=True`; Schemathesis chạy `--rm`, không dùng crash file | Có |
| FG-17 | Báo cáo của lần chạy cũ bị đọc nhầm | Thư mục báo cáo mới rỗng cho mỗi lần; máy kiểm đòi đúng một báo cáo JSON và thời điểm bắt đầu sau thời điểm seed | Thiết kế, chưa thử |

Luật khác của `check_fuzz.py`: test thuộc tính gọi API qua đích của `qa-targets.json`; mỗi `@given` và state machine của lần chính thức chạy dưới profile `official`; NC không sửa file nguồn đã tải; mỗi PR-n có dòng trong `test-cases.csv` và RTM; proxy NC-2 không mở cổng ra máy.

Luật tĩnh CF-0 → CF-11 của máy kiểm: [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4; ca đỏ: `tests/unit/test_false_green.py`, luật kết cục: `tests/unit/test_outcomes.py`.

## 7. Bắt đầu feature mới, đặt tên, đánh số

- Tên feature `<hệ thống>-<luồng>` (vd `toolshop-catalog-cart`); test ở `tests/<phần>/<feature>/`, báo cáo chính thức ở `schemathesis-report/<feature>/`.
- Feature đầu tiên của đồ án fuzz (Ví dụ (Toolshop)): danh mục sản phẩm và giỏ hàng, phạm vi tách hai bản như mục 4 (quyết định chủ kit 47).
- Mã của feature: `AC-n`, `PR-n` (thuộc tính), `NC-n`, `TC-xxx`, chữ ký `ST<mã> METHOD /path`, id ca VCR, cùng `Qn`, `O-xx`, `TD-xx`, `BUG-xx` như core; `Qn`, `BUG-xx` chạy tiếp số khi thêm feature.
- Requirement viết AC dạng `- **AC-n**: …` ở `qa-runs/<feature>/requirement/requirement.md`; hệ thống mẫu không có requirement nên đồ án viết ticket mô phỏng, oracle của thuộc tính là AC và câu trả lời `Qn`.
- Operation ghi đúng dạng `METHOD /path` của đặc tả (tham số trong `{}` giữ tên của đặc tả, vd `{productId}`); chữ ký so bằng chuỗi này.

## 8. Nơi lưu kết quả, trạng thái, chạy tiếp

### 8.1 Nơi lưu

- Tài liệu của feature ở `qa-runs/<feature>/` (`intake.md`, `q-and-a.md`, `requirement/requirement.md`, `fuzz-plan.md`, `test-cases.csv`, `triage.md`, `defects.md`, `rtm.md`); review ở `qa-runs/<feature>/reviews/`.
- Hồ sơ lần chính thức ở `qa-runs/<feature>/run-results/run-<UTC>.json`; báo cáo Schemathesis của lần chính thức ở `schemathesis-report/<feature>/<bản>/` (`report.json`, `junit.xml` LF, `vcr-failures.yaml` đã che, chỉ giữ các id ca mà JUnit nêu cho mỗi chữ ký, `RUN_ID` ghi mã lần chạy; không HAR, ndjson).
  - Báo cáo dựng trước ở `test-results/` và chỉ thay `schemathesis-report/<feature>/<bản>/` khi lần chính thức hợp lệ; báo cáo không đọc được hay còn token thì lần chạy `run-error` và báo cáo cũ giữ nguyên.
- Lần nháp ghi hồ sơ ở `test-results/fuzz-draft/<feature>/run-<UTC>.json`, đầu ra thô của mọi lần chạy ở `test-results/fuzz-<mode>/<feature>/run-<UTC>/` (không commit), không vào `run-results/` hay `schemathesis-report/`; cây đầy đủ ở [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 2.

### 8.2 Chạy tiếp

Đọc từ trên xuống, dòng đầu tiên khớp quyết định việc tiếp theo; không dòng nào bỏ qua review hay cổng.

| Có gì trong `qa-runs/<feature>/` | Nghĩa | Việc tiếp theo |
|---|---|---|
| `.qa-state.json` có `hitl_pending != null` | Chờ người duyệt | Nhắc người duyệt |
| Chưa có `intake.md` mang `Chốt HITL #0` | Chưa tiếp nhận hay chờ HITL #0 | `[0a]` |
| Có `Chốt HITL #0`, chưa có `requirement/requirement.md` | HITL #0 xong | Requirement; lần đầu: copy kit, bước 0 |
| Chỉ có requirement | Chưa bắt đầu | Bước 1 |
| `fuzz-plan.md` có thuộc tính nháp, chưa có `reviews/review-test-design.md` | Bước 1 xong | Soát bước 1 |
| `q-and-a.md` chưa có `Chốt HITL #1` | Chờ HITL #1 | HITL #1 |
| Chưa có `test-cases.csv` | HITL #1 xong | Bước 2 |
| Có `test-cases.csv`, chưa có `reviews/review-test-impl.md` | Bước 2 xong | Soát bước 2 |
| `fuzz-plan.md` chưa có `Chốt HITL #2` | Chờ HITL #2 | HITL #2 |
| Chưa có test của feature trong `tests/` | HITL #2 xong | Bước 3 |
| Có test, chưa có `reviews/review-script-gen.md` | Bước 3 xong | Soát bước 3, luật mục 5.2 |
| Có cổng ủy quyền, chưa có `reviews/pm/<yyyymmdd>-kickoff.md` và chưa ghi lý do bỏ | Thiếu review khởi động | project-manager soát hay ghi lý do bỏ (FZ-18, Khuyến nghị) |
| Chưa có lần chạy chính thức hợp lệ trong `run-results/` | Luật mục 5.2 đã cho | Bước 4 |
| Lần chạy mới nhất `run-error` hay `invalid-env` | Tạm dừng | Kiểm môi trường, chạy lần mới |
| `triage.md` còn `test-issue` chưa sửa | Vòng sửa | Bước 5 |
| Có lần chạy, chưa có `reviews/review-executor.md` | Bước 4 xong | Soát bước 4 |
| Có `real-bug` hay `spec-drift` chưa có "Quyết định HITL #3" | Chờ HITL #3 | HITL #3 |
| Bug đã duyệt chưa có trong `defects.md` | HITL #3 xong | Bước 6 |
| Chưa có `rtm.md` hay `rtm.md` cũ hơn lần chạy mới nhất | Bước 6 xong | Bước 7 |
| Chưa có `reviews/review-defects.md` | Bước 7 xong | Soát bước 6 + 7 |
| Chưa có `reviews/review-final.md` | Chờ review cuối | Bước 8 |
| Review cuối đã xử lý, commit chưa duyệt | Chờ cổng commit | Trình danh sách commit |
| Commit đã duyệt | Feature hoàn tất | Feature sau hay bước 9 |

- Mốc cổng nằm trong file có commit (`intake.md`, `q-and-a.md`, `fuzz-plan.md`, `triage.md`), nên mất `.qa-state.json` thì bảng vẫn không nhảy qua cổng.
- Bảng này là bảng chạy tiếp duy nhất của topic; lệnh điều phối trỏ tới đây.

## 9. Test lại

- Sản phẩm thật: bug `Fixed` đi luồng test lại có cổng "Test lại" (khuôn trạng thái ở [pipeline-principles-core.md](pipeline-principles-core.md) mục 7): chạy lại lần chính thức với cùng seed, `-n`, đặc tả của bản có bản sửa; chữ ký của bug phải mất, không thêm chữ ký mới ngoài triage; thuộc tính liên quan xanh; NC liên quan đỏ đúng chỗ.
- Hệ thống mẫu không có đội sửa: bug giữ `Deferred` có quyết định của người duyệt ở HITL #3.
- Bản mới của hệ thống mẫu là đích mới (HITL #0 bổ sung): đặc tả mới, SHA-256 mới, triage mới; kết quả trước / sau không trộn trong một RTM.

## 10. Hoàn tất đợt test

- Như [pipeline-principles-core.md](pipeline-principles-core.md) mục 9; báo cáo hoàn tất thêm bảng môi trường ở đầu, bảng phủ operation × loại kiểm, bảng triage theo loại và theo bản, kết quả PR, NC, so hai bản (bằng chứng phụ), giới hạn đã biết (operation chỉ nhận 404, phạm vi giỏ hàng chỉ một bản), mục "Cải tiến trong tương lai".
- Báo cáo hoàn tất liệt kê chữ ký của lần chạy `reference` và của operation khảo sát ở một mục riêng (bằng chứng đối chiếu, khảo sát; không triage).
- Báo cáo đóng đợt ghi có cổng ủy quyền hay không và trỏ review khởi động của project-manager hay nêu việc bỏ (FZ-18).
- Gỡ bộ bằng `python scripts/stack.py down` (container, volume, mạng; gồm proxy NC); giữ ảnh khi còn đồ án dùng; `schemathesis-report/` của lần chính thức giữ lại để người đọc xem.

## 11. Định nghĩa xong cho một feature

**Nhóm 1 (quy trình)**:

- [ ] `qa-runs/<feature>/` đủ tài liệu của mục 4; review của mọi bước đã chạy; `check_docs.py`, `check_fuzz.py` 0 lỗi.
- [ ] Phạm vi từng bản khớp `scope.json` đã duyệt; tập operation chọn bằng đúng tập phạm vi ở cả hai bản; mọi operation trong phạm vi có ca được nhận hay lý do ở "Giới hạn đã biết".
- [ ] Một lần Schemathesis chính thức trên mỗi bản đúng cấu hình đã duyệt, có báo cáo JSON, JUnit, cassette đã che; mọi chữ ký trong phạm vi triage (lần chạy vai `triage`, mục 6.1) có dòng triage; chữ ký của lần chạy `reference` và của operation khảo sát liệt kê ở báo cáo hoàn tất.
- [ ] Thuộc tính `PR-n` đã duyệt ở HITL #2 chạy dưới profile `official` với seed ghi lại, mỗi thuộc tính trên đúng bản đã khai ở `scope.json` (bộ mẫu: PR-1, PR-2 trên with-bugs, PR-5 trên sprint5); NC-1 → NC-4 đỏ đúng chỗ ở lần chính thức.
- [ ] So hai bản có kết quả trên giao operation, ghi là bằng chứng phụ.
- [ ] Bug có `curl` tái hiện ≥ 2 lần; câu hỏi `spec-drift` có câu trả lời hay ghi mở ở báo cáo; RTM sinh bằng script, không còn TC "đạt" không có lần chạy hợp lệ.
- [ ] Quét riêng tư và quét token sạch; cổng ủy quyền (nếu có) có ngày xác nhận, có review khởi động của project-manager hay lý do bỏ (FZ-18, Khuyến nghị).

**Nhóm 2 (sẵn sàng phát hành, chỉ với sản phẩm thật)**: không còn chữ ký `real-bug` High trở lên đang mở trừ chấp nhận rủi ro ghi rõ; mọi `spec-drift` đã có quyết định sửa đặc tả hay sửa code.

## 12. CI

- Code mẫu có workflow CI `.github/workflows/checks.yml`: Python 3.12 + Docker trên runner amd64, không cần Node; ba job `checks`, `stack`, `secrets`; secret của repo `TS_EMAIL`, `TS_PASSWORD`.
  - Job `checks`: test đơn vị của script (ca đỏ FG-nn), `check_fuzz.py`, `check_docs.py`; không hệ thống được test.
  - Job `stack`: hai bản thật trên runner (ảnh ghim digest, nginx chính thức thay ảnh web arm64, mật khẩu ngẫu nhiên): lần nháp mọi feature của `qa-runs/` với **cùng seed, cùng `-n`, cùng settings** của lần chính thức, so với lần chính thức hợp lệ mới nhất, RTM sinh lại so bản commit.
  - Job `secrets`: Gitleaks ghim digest (bắt JWT nếu báo cáo chưa che).
- CI không bao giờ tạo lần chính thức (cần cổng của người và cây sạch ở máy), nên lần chạy của CI không vào RTM.
- CI xanh nghĩa là lần nháp tái hiện lần chính thức: `python scripts/compare_draft.py <feature>` so theo chữ ký (gồm chữ ký của operation khảo sát, in riêng) và theo test id; khác cấu hình (seed, `-n`, digest, SHA-256 đặc tả) là mã 2 (FZ-07). Không dùng `-n` nhỏ hơn cho CI: khác `-n` là khác chữ ký.
- Ước lượng job 6–8 phút (kéo ảnh khoảng 340 MB, hai bản, PR, NC); chưa chạy thật trên runner. (Khuyến nghị; K lần thăm dò 2026-12-24)

## Nguồn

- Khung pipeline: [pipeline-principles-core.md](pipeline-principles-core.md) mục 3, 10, 11, 12; thứ tự mục theo topic `api-contract-pact` của kit.
- Quyết định chủ kit 47 (phạm vi tách hai bản, script Python, bản ghim); quyết định chủ kit 46 (nhóm API nâng cao), 36 (giảm trước điểm yếu).
- Tài liệu Schemathesis (check, pha, xác thực, báo cáo), tài liệu Hypothesis (settings, state machine): nguồn O đọc 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17).
- Câu hỏi requirement, NC, mục 6.4, số đo, hành vi hai bản: lần thăm dò của topic 2026-12-24 (K, ý của kit).
- Review khởi động của project-manager khi cổng ủy quyền: bài học đồ án C số 12 ([sources-core.md](sources-core.md) mục 2.16), hiệu lực Khuyến nghị (mức Bắt buộc chờ chủ kit, BL-83).
