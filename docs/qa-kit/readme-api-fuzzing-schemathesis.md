# Topic api-fuzzing-schemathesis

Tài liệu và code mẫu của topic fuzz API theo đặc tả OpenAPI bằng Schemathesis, kèm thuộc tính nghiệp vụ bằng Hypothesis, trên hệ thống cục bộ.

- **Pipeline**: `[0a]`, `[0]` → `[9]`; HITL #0 → #3, commit / push
- **Mã**: `FZ-01` → `FZ-18`, `LFZ-01` → `LFZ-12`, `CK-FZ`
- **Nhóm**: API nâng cao (quyết định chủ kit 46)
- **Topic nền**: không có (quyết định chủ kit 47)
- **Đích khi copy**: `docs/qa-kit/`; `starter/` vào gốc
- **Đã kiểm chứng**: lần thăm dò

## Mục tiêu

- Nói đủ cho một AI mới mở đồ án fuzz API: chỉ gửi request tới đích cục bộ đã duyệt, đặc tả tải theo commit ghim và checksum, Schemathesis chạy bằng ảnh ghim digest với cấu hình cố định, mọi chữ ký của lần chạy vai `triage` có dòng triage, thuộc tính có oracle từ requirement, đối chứng âm đỏ đúng chỗ, báo cáo đã che token.
- Topic không kéo Playwright vào đồ án: code mẫu tự đủ (Python, pytest, Hypothesis, Schemathesis trong Docker, vài script), không trình duyệt, không MCP.
- Quy ước link: README này và file md của topic cùng nằm ở `docs/qa-kit/` sau khi copy, nên link bằng tên trần; file core, agent, code mẫu ghi tên trong dấu `…`.

## Cách dùng

**Mở đồ án mới** (ở repo kit)

1. Đưa yêu cầu cho AI, vd "Fuzz API danh mục và giỏ hàng của `<hệ thống>` chạy cục bộ theo đặc tả OpenAPI, kèm thuộc tính nghiệp vụ". AI tiếp nhận `[0a]`, ghi `intake.md` (đích, ảnh và digest, đặc tả ghim, phạm vi operation từng bản, tài khoản, seed, `-n`) rồi dừng ở HITL #0; chưa có request nào tới hệ thống.
   - Lời giao việc đã định đích, bản ghim, phạm vi (và ủy quyền cổng): AI vẫn viết `intake.md` đầu tiên, chép quyết định từ lời giao việc, ghi dòng ủy quyền ở bảng "Cổng ủy quyền" của `q-and-a.md`, rồi mới copy kit và dựng bước 0. Có cổng ủy quyền thì project-manager nên viết review khởi động trước lần chính thức (FZ-18, Khuyến nghị).
2. Sau HITL #0: `node tools/kickoff-copy.mjs --topic=api-fuzzing-schemathesis --to=<thư mục đồ án>`; điền `docs/qa-kit/setup-env-api-fuzzing-schemathesis.md`; làm `CK-KICKOFF-01` → `21`; bước 0: tạo `.venv` từ `requirements.lock`, tải đặc tả ghim, dựng hai bản bằng ảnh ghim digest, seed, smoke lần nháp ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 4).
3. Ở repo đồ án: `/qa-orchestrator <feature>`; AI đi bước 1 → 9, dừng ở HITL #1 → #3 và cổng commit.

**Phạm vi của topic và của code mẫu, việc đồ án tự làm**

- Phạm vi bản mẫu "tách hai bản" (quyết định chủ kit 47): triage Schemathesis trên 20 operation danh mục và PR-1, PR-2 trên `sprint5-with-bugs`; so hai bản trên 19 operation chung chỉ là bằng chứng phụ; PR-5 (giỏ hàng) và khảo sát giỏ hàng chỉ chạy trên `sprint5`, vì bản with-bugs không có `/carts`, nên giỏ hàng không có đối chiếu khác biệt.
- Định nghĩa xong ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 11) đòi mọi thuộc tính `PR-n` đã duyệt ở HITL #2, NC-1 → NC-4 và triage mọi chữ ký của lần chạy vai `triage`; chữ ký của lần chạy `reference` và khảo sát chỉ liệt kê ở báo cáo.
- Code mẫu có feature mẫu `example`: PR-1, PR-2 (with-bugs), PR-5 (sprint5), một lần chạy Schemathesis mỗi bản (FR-01 vai `triage` trên with-bugs, FR-02 vai `reference` trên sprint5) và NC-1 → NC-4; PR-3, PR-4, PR-6 là ví dụ thuộc tính đồ án có thể thêm; đồ án viết test của feature mình ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 2).
- Đồ án luôn tự làm: requirement mô phỏng và câu hỏi (gồm hai câu hỏi giỏ hàng), `fuzz-plan.md`, mục của feature trong `fuzz/scope.json`, triage và bug của feature.
- Operation của sprint5 có id ULID thường chỉ nhận 404; đồ án chọn cách xử lý và ghi ở `fuzz-plan.md`, không để chúng làm lần chạy trông như đạt (FZ-09).
- Kết quả đã đo chỉ là của lần thăm dò; topic chưa có đồ án thật, CI của code mẫu chưa chạy trên runner (pipeline mục 12).

**Thêm feature vào đồ án đã có**

- Chạy `/qa-orchestrator <feature mới>`; bảng chạy tiếp ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 8.2) bắt đầu từ `[0a]` hay gộp HITL #0 vào HITL #1 khi cùng đích và cùng bản ghim.
- Dùng lại: bước 0, template, `scripts/`, hook xác thực, compose; thêm mục của feature ở `fuzz/scope.json`, test ở `tests/<phần>/<feature>/`. Bản mới của hệ thống thì thêm dòng ở `sut/sources.json` và tải lại.
- Đặt tên, đánh số: pipeline mục 7.

**Cấu trúc đồ án sau khi copy**

```text
<đồ án>/
├── CLAUDE.md, README.md            # thứ tự đọc cho AI; trang đầu cho người đọc
├── .claude/agents/, commands/      # agent của topic, lệnh /qa-orchestrator
├── docs/qa-kit/                    # file core và topic, readme-api-fuzzing-schemathesis.md, bản đồ README.md
├── docs/ke-hoach-kiem-thu.md, ai-log.md
├── qa-targets.json, docker-compose.yml, nginx/   # đích được phép; bộ ghim digest
├── requirements.in, requirements.lock
├── sut/                            # sources.json; downloads/ (không commit)
├── fuzz/                           # hooks.py (xác thực), scope.json (phạm vi, cấu hình)
├── schemathesis-report/            # báo cáo lần chính thức, đã che token
├── qa-runs/<feature>/              # intake, requirement, fuzz-plan, test-cases.csv,
│                                   # viewpoint.csv, q-and-a, triage, defects, rtm,
│                                   # reviews/, run-results/, evidence/bugs/<BUG>/
├── scripts/                        # fetch_sources, stack, run_tests, máy kiểm, so sánh, build_rtm, repro, redact, lib/
└── tests/                          # properties/, fuzz/, negative-controls/, unit/
```

Cây đầy đủ và tên file chính xác: [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 2.

## Agent của topic

Sơ đồ cho thấy agent của từng bước theo bảng vai ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 3), file chính mỗi agent ghi, cổng của người và vòng soát của qa-reviewer. Hình khối: chữ nhật = orchestrator, agent theo bước; bo tròn = qa-reviewer, project-manager; hình thoi = cổng của người; lục giác = luật do orchestrator, script áp; hình bình hành = file.

```mermaid
flowchart TD
    OR["orchestrator<br/>/qa-orchestrator"]
    S0A["[0a] intake"]
    F0[/"intake.md, q-and-a.md"/]
    H0{"HITL #0: chủ hệ thống<br/>đích, bản ghim, phạm vi"}
    S1["[1] test-design<br/>đọc đặc tả, GET chỉ đọc"]
    F1[/"spec-review, viewpoint,<br/>fuzz-plan: thuộc tính nháp"/]
    H1{"HITL #1: người duyệt<br/>câu trả lời, thuộc tính PR-n"}
    S2["[2] test-impl"]
    F2[/"test-cases.csv, fuzz-plan,<br/>scope.json"/]
    H2{"HITL #2: QA lead<br/>cấu hình, NC, ngưỡng"}
    S3["[3] script-gen-schemathesis<br/>lần nháp, triage nháp, NC đỏ"]
    F3[/"tests/phần/feature/"/]
    PM(["project-manager<br/>review khởi động khi ủy quyền"])
    GD{{"Luật trước lần chạy chính thức<br/>check_fuzz, ba nhãn cổng"}}
    S4["[4] executor-schemathesis<br/>CSDL vừa seed, một lần"]
    FR[/"run-results/, schemathesis-report/,<br/>triage.md"/]
    S5["[5] script-gen-schemathesis<br/>khi có test-issue"]
    H3{"HITL #3: QA lead<br/>bug, spec-drift"}
    S6["[6] bug-reporter"]
    F6[/"defects.md, evidence/bugs/"/]
    F7[/"rtm.md"/]
    QR(["qa-reviewer: sau mỗi bước, [8], [9]<br/>họ chung, CK-FZ"])
    HC{"Cổng commit / push<br/>chủ repo"}
    OR -- "gọi theo bước" --> S0A
    S0A --> F0 --> H0 --> S1 --> F1 --> H1 --> S2 --> F2 --> H2 --> S3 --> F3 --> GD
    PM -. "có cổng ủy quyền" .-> GD
    GD -- "đạt" --> S4
    S4 --> FR
    S4 -. "test-issue" .-> S5
    S5 -. "testware đã sửa, nháp lại" .-> S4
    FR -- "real-bug, spec-drift" --> H3 --> S6 --> F6
    F6 -- "[7] orchestrator: build_rtm.py" --> F7
    OR -- "gọi soát đầu ra" --> QR
    QR -. "Phải làm lại, tối đa 1 lần" .-> OR
    F7 -- "[8] review cuối" --> QR
    QR -- "review-final.md" --> HC

    classDef agent fill:#E1F5EE,stroke:#1D9E75,color:#1b1b1b
    classDef review fill:#E8E6FA,stroke:#6a5fc9,color:#1b1b1b
    classDef human fill:#FAEEDA,stroke:#BA7517,color:#1b1b1b
    classDef file fill:#FAECE7,stroke:#D85A30,color:#1b1b1b
    class OR,S0A,S1,S2,S3,GD,S4,S5,S6 agent
    class QR,PM review
    class H0,H1,H2,H3,HC human
    class F0,F1,F2,F3,FR,F6,F7 file
```

Đọc sơ đồ:

- `run_tests.py --official` kiểm lại ba nhãn `Chốt HITL #0` (`intake.md`), `Chốt HITL #1` (`q-and-a.md`), `Chốt HITL #2` (`fuzz-plan.md`) trước khi chạy; thiếu nhãn thì dừng (FZ-16; [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 5.1).
- Có cổng ủy quyền thì review khởi động của project-manager nên có trước bước 4; thiếu thì orchestrator báo người duyệt (FZ-18, Khuyến nghị; pipeline mục 5.2).
- Topic không có healer: vòng `[5]` là script-gen-schemathesis sửa testware, tối đa 2 vòng mỗi TC (pipeline mục 3).
- Bước 7 không có dòng riêng trong bảng vai ngoài orchestrator: `rtm.md` sinh bằng `python scripts/build_rtm.py <feature>`, chỉ từ lần chạy chính thức hợp lệ ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4).

## Cấu trúc vận hành

Sơ đồ cho thấy những gì chạy trên máy trong một lần chạy chính thức: phiên AI, script, máy kiểm, hai bản hệ thống trong Docker, container Schemathesis, kết quả. Hình khối: hình thoi = người; chữ nhật = phiên AI, script, container đang chạy; lục giác = máy kiểm (cho qua hay chặn); bo tròn = kiểm tra trên CI; hình bình hành = file, thư mục; subgraph = máy, Docker, repo, CI.

```mermaid
flowchart LR
    NG{"Người duyệt<br/>HITL, commit / push"}
    subgraph MAY["Máy chạy test"]
        AI["Phiên Claude Code<br/>/qa-orchestrator, agent"]
        subgraph REPO["Repo đồ án, .venv Python 3.12"]
            FS["fetch_sources.py<br/>SHA-256"]
            RT["run_tests.py<br/>--draft / --official"]
            PY["pytest + Hypothesis<br/>PR, NC-3, NC-4"]
            GK{{"qa-targets.json, ba nhãn cổng,<br/>scope.json, check_fuzz, cây sạch"}}
            SRC[/"sut/sources.json,<br/>downloads: không commit"/]
            OUT[/"run-results/, schemathesis-report/:<br/>đã che token; triage.md, rtm.md"/]
        end
        subgraph DK["Docker, cổng 127.0.0.1"]
            WB["with-bugs :8091<br/>nginx, API, MariaDB"]
            CL["sprint5 :8092<br/>nginx, API, MariaDB"]
            ST["Schemathesis 4.36.5 (ảnh ghim)<br/>trong mạng compose, --rm"]
            NP["proxy NC-2<br/>trong mạng compose"]
        end
    end
    subgraph CI["CI"]
        CK(["test đơn vị, máy kiểm, hai bản trên runner,<br/>nháp cùng seed và -n so chính thức, Gitleaks"])
    end
    NG -- "duyệt, quyết định" --> AI
    AI -- "chạy" --> FS
    AI -- "chạy" --> RT
    SRC -- "URL theo commit" --> FS
    RT -- "kiểm trước khi chạy" --> GK
    GK -- "đạt: seed, thuộc tính" --> PY
    PY --> WB
    PY --> CL
    GK -- "đạt: lệnh dựng từ scope.json" --> ST
    ST --> WB
    ST --> CL
    ST -. "NC-2" .-> NP
    NP -.-> WB
    RT -- "che token, ghi hồ sơ" --> OUT
    CK -. "bộ của chính CI,<br/>không tới máy khác" .-> OUT

    classDef agent fill:#E1F5EE,stroke:#1D9E75,color:#1b1b1b
    classDef review fill:#E8E6FA,stroke:#6a5fc9,color:#1b1b1b
    classDef human fill:#FAEEDA,stroke:#BA7517,color:#1b1b1b
    classDef file fill:#FAECE7,stroke:#D85A30,color:#1b1b1b
    class AI,FS,RT,PY,GK,WB,CL,ST,NP agent
    class CK review
    class NG human
    class SRC,OUT file
```

Đọc sơ đồ:

- `run_tests.py` không đạt điều kiện (đích ngoài `qa-targets.json`, `scope.json` sai, nhãn cổng chưa điền ở lần chính thức, đặc tả sai SHA-256, thiếu biến tài khoản) thì không chạy gì, mã 2 (FZ-01, FZ-03, FZ-16).
- Schemathesis chạy trong mạng compose của từng bản, không qua cổng máy, nên giống nhau trên máy và trên CI; `--url` là đích được phép của bản đó (FZ-01).
- Mỗi phần chạy sau một lần seed lại (gồm xoá cache); báo cáo vào thư mục mới rỗng, che token trước khi ghi `schemathesis-report/` (FZ-04, FZ-05).
- Lần nháp ghi ở `test-results/fuzz-draft/<feature>/`, không vào `run-results/` hay `schemathesis-report/` (tooling mục 4).
- CI dựng hai bản của chính nó trên runner, chạy nháp mọi feature với cùng seed, cùng `-n` và so với lần chính thức; CI không tạo lần chính thức (pipeline mục 12).

## File

| File | Là gì | Dùng khi nào | Ai đọc | Ai ghi |
|---|---|---|---|---|
| `pipeline-api-fuzzing-schemathesis.md` | Bước, bảng vai (agent phải copy), 3 sơ đồ (luồng chính, thứ tự lần chính thức, hai bản), câu hỏi requirement, thuộc tính PR-n, NC-1 → NC-4, bảng cổng, kết cục, triage, 17 cách báo đạt sai FG-01 → FG-17, bảng chạy tiếp, định nghĩa xong, CI | Mở đồ án; mỗi feature | Orchestrator, mọi agent, người duyệt | Người giữ kit |
| `rules-api-fuzzing-schemathesis.md` | Quy tắc `FZ-01` → `FZ-18` | Mọi bước | Mọi agent, qa-reviewer | Người giữ kit |
| `lessons-learned-api-fuzzing-schemathesis.md` | Bài học `LFZ-01` → `LFZ-12` (lần thăm dò) và bài học đã có mã áp cho topic | Trước mỗi lượt soát, trước khi viết test | qa-reviewer, test-design, script-gen-schemathesis, executor-schemathesis | Người giữ kit, sau mỗi đồ án |
| `checklist-api-fuzzing-schemathesis.md` | Họ checklist `CK-FZ-01` → `CK-FZ-21` của qa-reviewer | Mỗi lượt soát | qa-reviewer | Người giữ kit |
| `setup-env-api-fuzzing-schemathesis.md` | Phiếu môi trường: hệ thống mẫu, đích, đặc tả ghim, phạm vi từng bản, tài khoản, cấu hình, người quyết | Trước bước 0 | AI mở đồ án | Chủ đồ án điền ở bản copy |
| `tooling-api-fuzzing-schemathesis.md` | Công nghệ ghim bản, cây thư mục, dựng môi trường, lệnh và hợp đồng script, luật `CF-n`, khuôn `scope.json` và CSV, việc cần chỉnh, bảng công cụ của agent, nâng phiên bản | Bước 0; khi chạy, khi phân tích | Mọi agent, người dựng dự án | Người giữ kit |
| `template-fuzz-plan-api-fuzzing-schemathesis.md` | Khung `fuzz-plan.md`: phạm vi từng bản, cấu hình Schemathesis, thuộc tính, NC, so hai bản | Bước 1, 2, 3 | test-design, test-impl, script-gen-schemathesis, qa-reviewer | Đồ án điền; kit giữ khung |
| `template-triage-api-fuzzing-schemathesis.md` | Khung `triage.md`: lần chạy, bảng chữ ký máy đọc, PR, NC, quyết định HITL #3, sửa testware | Bước 3, 4, 5 | script-gen-schemathesis, executor-schemathesis, bug-reporter, qa-reviewer | Đồ án điền; kit giữ khung |
| `glossary-api-fuzzing-schemathesis.md` | Thuật ngữ fuzz theo đặc tả, kiểm thử dựa trên thuộc tính, Schemathesis, Hypothesis | Gặp thuật ngữ lạ | Mọi người | Người giữ kit |
| `starter/` | Code mẫu Python: compose, tải đặc tả, dựng và seed hai bản, script chạy, máy kiểm, so sánh, RTM, tái hiện, che token, CI, feature mẫu, test đơn vị (ca đỏ FG-nn); chi tiết ở README của code mẫu | Bước 0 | Người dựng dự án | Người giữ kit; đồ án chỉnh bản copy |

## Thứ tự đọc và file nào dẫn tới file nào

Sơ đồ cho thấy file của topic đọc sau file core. Hình khối: hình bình hành = file; chữ nhật = agent, lệnh.

```mermaid
flowchart TD
    subgraph CORE["core"]
        RC[/"rules-core.md"/]
        PP[/"pipeline-principles-core.md"/]
        LC[/"lessons-learned-core.md"/]
    end
    subgraph TOP["topic api-fuzzing-schemathesis"]
        SE[/"setup-env"/]
        FP[/"template-fuzz-plan,<br/>template-triage"/]
        PL[/"pipeline"/]
        RU[/"rules"/]
        LL[/"lessons-learned"/]
        TO[/"tooling, starter/"/]
        CK[/"checklist"/]
    end
    OR["/qa-orchestrator và agent"]
    RC --> RU
    LC --> LL
    PP --> PL
    SE --> TO
    PL -- "bảng vai" --> OR
    FP --> OR
    RU --> OR
    LL --> OR
    CK --> OR

    classDef agent fill:#E1F5EE,stroke:#1D9E75,color:#1b1b1b
    classDef review fill:#E8E6FA,stroke:#6a5fc9,color:#1b1b1b
    classDef human fill:#FAEEDA,stroke:#BA7517,color:#1b1b1b
    classDef file fill:#FAECE7,stroke:#D85A30,color:#1b1b1b
    class OR agent
    class RC,PP,LC,SE,FP,PL,RU,LL,TO,CK file
```

Đọc sơ đồ:

- Quy tắc và bài học đọc theo thứ tự core → topic này; quy tắc của topic thắng khi trái, lý do ghi trong khối.
- Mở đồ án: phiếu setup-env trước, rồi tooling và code mẫu; khung kế hoạch fuzz dùng ở bước 1, 2, 3, khung triage ở bước 3, 4, 5.

Thứ tự đọc dạng danh sách:

1. Mở đồ án: `kickoff-checklist-core.md` → [setup-env-api-fuzzing-schemathesis.md](setup-env-api-fuzzing-schemathesis.md) → [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) → README của code mẫu (sau khi copy nằm ở `docs/qa-kit/`).
2. Mỗi feature: `rules-core.md` → [rules-api-fuzzing-schemathesis.md](rules-api-fuzzing-schemathesis.md); `pipeline-principles-core.md` → [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md); `lessons-learned-core.md` → [lessons-learned-api-fuzzing-schemathesis.md](lessons-learned-api-fuzzing-schemathesis.md); [template-fuzz-plan-api-fuzzing-schemathesis.md](template-fuzz-plan-api-fuzzing-schemathesis.md) ở bước 1, [template-triage-api-fuzzing-schemathesis.md](template-triage-api-fuzzing-schemathesis.md) ở bước 3.
3. Khi cần: [glossary-api-fuzzing-schemathesis.md](glossary-api-fuzzing-schemathesis.md), [checklist-api-fuzzing-schemathesis.md](checklist-api-fuzzing-schemathesis.md).

## Liên hệ với thư mục khác

- `agents/`: `intake`, 5 agent của bảng vai (gồm `script-gen-schemathesis`, `executor-schemathesis`, agent mới của topic), `qa-reviewer`, `project-manager`; bảng công cụ của agent ở tooling mục 7 (topic không có file `mcp-`).
- `commands/`: `qa-orchestrator-api-fuzzing-schemathesis.md` (copy thành `/qa-orchestrator`).
- `topics/api-contract-pact/`: không phải topic nền; cùng nhóm API nâng cao; cách làm nguồn ghim checksum, nhãn cổng máy đọc, lần chính thức do script kiểm, bảng cách báo đạt sai theo topic đó, viết lại trong khối của topic này.
- Đồ án thật dựng từ topic: `qa-api-fuzzing-schemathesis` (làm sau topic, bài học về kit theo vòng đời; quyết định chủ kit 17, 47).

## Nguồn

- Khuôn file: `topics/README.md` của kit (chỉ ở kit) mục "Khuôn file của một topic"; khuôn theo topic `api-contract-pact`; quyết định chủ kit 47.
- Sơ đồ agent và vận hành: bảng vai, thẻ bước và bảng cổng ở pipeline mục 3 → 5; tooling mục 2 → 4.
- Lần thăm dò môi trường của topic 2026-12-24 (K): hai bản Toolshop song song, Schemathesis bằng ảnh ghim, Hypothesis trên Python 3.12, NC-1 → NC-4, các cách báo đạt sai.
- Nguồn O: tài liệu Schemathesis, Hypothesis, uv, văn bản giấy phép Toolshop ([sources-core.md](sources-core.md) mục 2.17).
