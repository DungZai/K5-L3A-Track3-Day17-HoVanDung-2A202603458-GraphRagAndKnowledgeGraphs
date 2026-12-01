# Báo cáo Lab Day 17 — Agent Knowledge Base

**Họ tên** Ho Van Dung · **MSSV** 2A202603458 · **Provider** OpenAI · **Strong** `gpt-5.4-mini` · **Fast** `gpt-5.4-nano`

## 0. Đọc repo

- Benchmark dùng chung model trả lời và bộ 25 câu. Mỗi worker giữ bộ đếm token riêng. `llm.imap()` cộng số liệu của worker vào bộ đếm luồng gọi qua `_merge(parent, child)`. Benchmark chốt số liệu lượt trả lời trước khi gọi judge. [kb/llm.py](kb/llm.py) · [kb/benchmark.py](kb/benchmark.py)
- Metadata gồm `url`, `title`, `section`, `prev`, `next`, `links`, `symbols`. Crawler dùng điều hướng `prev` và `next` để tìm trang lân cận. Agent liệt kê trang từ `links` và `next`. Graph tạo cạnh `NEXT`, `LINKS_TO` và `MENTIONS` từ `next`, `links` và `symbols`. [kb/crawl.py](kb/crawl.py) · [kb/agentic_rag.py](kb/agentic_rag.py) · [kb/graph_build.py](kb/graph_build.py)
- Có 13 `single_hop`, 4 `multi_hop`, 3 `cross_component`, 2 `aggregation`, 2 `unanswerable` và 1 `conflict`. Nhìn lại thiết kế sau lần chạy, giả thuyết là flat RAG dễ gặp khó ở câu mâu thuẫn hoặc đa bước vì top 6 phải bao quát nhiều nguồn trong một lượt truy xuất.

## 1. Khám phá corpus

| Section          | Trang | Section          |   Trang |
| ---------------- | ----: | ---------------- | ------: |
| `about`          |     5 | `integrations`   |       6 |
| `basics`         |     8 | `site`           |       1 |
| `best-practices` |     7 | `timeline-js`    |      24 |
| `examples`       |    13 | `timeline-react` |      21 |
| `features`       |    12 | `graph-nexus`    |       3 |
| `installing`     |    10 | **Tổng**         | **110** |

Ngắn nhất `examples-teammessages` (105 ký tự), dài nhất `graph-nexus-timeline-js-api` (41.246 ký tự). Wiki đánh dấu 16 trang gần trùng. Cặp Accessibility của Timeline React và Timeline JS có Jaccard 0,638 trên shingle 5 từ. Ba API symbol xuất hiện ở nhiều trang nhất là `Chart.load` (12), `Chart.layout` (10) và `Chart.foreground` (8).

Nếu các đoạn gần trùng cùng xếp hạng cao, chúng có thể chiếm nhiều vị trí trong top 6 và làm giảm số nguồn khác nhau được đưa vào ngữ cảnh. Ở `q09`, cả hai cách chia đoạn đều tìm được Map Mode và bỏ sót Combos, nên mỗi cách chỉ truy xuất được một trong hai trang chuẩn cho câu hỏi liên thành phần.

## 2. Chunking, BM25, flat RAG

Số trang chuẩn xuất hiện trong top 6 chunk BM25 của mỗi chiến lược.

| Câu | Trang chuẩn                                      | `fixed` | `heading` |
| --- | ------------------------------------------------ | ------: | --------: |
| q01 | WebGL                                            |     1/1 |       1/1 |
| q06 | Self Links, Graph Centrality                     |     2/2 |       2/2 |
| q07 | Graph Centrality                                 |     1/1 |       1/1 |
| q09 | Map Mode, Combos                                 |     1/2 |       1/2 |
| q11 | PDF Export, Security, Platforms and Dependencies |     2/3 |       3/3 |

Breadcrumb đưa tiêu đề trang và đề mục vào phần văn bản BM25 lập chỉ mục. Tokenizer biến `setMapMode` thành `setmapmode`, `set`, `map`, `mode`, nên truy vấn có thể khớp tên API hoặc các từ cấu thành. [kb/chunking.py](kb/chunking.py) · [kb/retriever.py](kb/retriever.py)

## 3. Agentic loop

| Câu và nguồn trace                | Bước | Hành động                             | Dừng vì                                             |
| --------------------------------- | ---: | ------------------------------------- | --------------------------------------------------- |
| q01, cache benchmark              |    1 | `answer`                              | Judge đánh dấu đủ bằng chứng                        |
| q09, kiểm thử offline với LLM giả |    2 | `follow_links` từ Map Mode → `answer` | Judge giả đánh dấu đủ sau khi thêm 1 mục bằng chứng |
| q24, cache benchmark              |    2 | `search` → `search`                   | Lượt tìm kiếm thứ hai không thêm bằng chứng         |

Trong 25 trace khôi phục từ benchmark, có 0 lượt chọn `follow_links`. So với flat, agentic dùng thêm 1,4 lượt gọi, 1.232 token vào và 74 token ra mỗi câu theo bảng đã làm tròn. Độ trễ trung bình tăng từ 1,22 lên 3,02 giây và accuracy giảm từ 98% xuống 94% trong lần chạy này. [Benchmark](out/benchmark.md)

## 4. Compiled wiki

Wiki lập chỉ mục 110 trang thành 22 bài chủ đề, ghi 19 dòng `CONFLICT`. Chi phí index là 132 lượt gọi, 195.547 token vào, 55.755 token ra và 0,2337 USD. [Số liệu lập chỉ mục](out/index_costs.json)

> CONFLICT: Using PDF chart export requires importing PDFKit and optionally SVG-to-PDFKit as third-party plugins [graph-nexus-about-security] vs Nexus doesn't extend any base JavaScript prototypes, define global variables, or depend on any third party libraries [graph-nexus-basics-architecture].

Dòng gắn nhãn ở trên đặt yêu cầu plugin của tính năng PDF cạnh một mô tả về thư viện lõi. Hai nguồn cùng nói về xuất PDF là mục Dependencies trong **PDF Export**, ghi bộ ghi PDF tích hợp sẵn, và **Security**, ghi phải import PDFKit và có thể dùng thêm SVG-to-PDFKit. [PDF Export](data/raw/graph-nexus-features-pdf-export.md#dependencies) · [Security](data/raw/graph-nexus-about-security.md)

## 5. Knowledge graph

Đồ thị có **1.040 nút và 3.935 cạnh**. Số nút theo loại gồm 266 Symbol, 208 Feature, 137 Value, 122 Option, 110 Page, 61 Method, 42 Library, 33 Component, 20 Mode, 19 Event, 11 Section và 11 Object.

| Lớp           |  Cạnh | Số lượng theo quan hệ                                                                                                                             |
| ------------- | ----: | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| Deterministic | 1.242 | `MENTIONS` 434, `LINKS_TO` 347, `MEMBER_OF` 256, `IN_SECTION` 110, `NEXT` 95                                                                      |
| LLM           |   918 | `CONFIGURED_BY` 274, `REQUIRES` 214, `PART_OF` 182, `DEFAULT_IS` 121, `ALTERNATIVE_TO` 52, `IGNORES` 39, `INCOMPATIBLE_WITH` 21, `REPLACED_BY` 15 |
| Derived       | 1.775 | `MENTIONED_IN` 1.145, `RELATED` 630                                                                                                               |

Trong 922 triple ứng viên, giữ 918, loại 3 vì ontology (0,33%) và 1 vì evidence (0,11%). Có 2 phản hồi không trả về mảng triple hợp lệ. Chi phí index là 0,3882 USD. [Số liệu lập chỉ mục](out/index_costs.json)

- Ba triple có bằng chứng trực tiếp gồm `map mode → REQUIRES → Leaflet.js` cho phụ thuộc runtime, `map mode → CONFIGURED_BY → leaflet` cho tùy chọn Leaflet, và `Self Links → CONFIGURED_BY → selfLinks` cho tùy chọn bật self links. [Map Mode](data/raw/graph-nexus-basics-map-mode.md) · [Self Links](data/raw/graph-nexus-features-self-links.md)
- `GraphNexus.getGraphEngine → REQUIRES → selfLinks` qua bộ lọc với evidence `getGraphEngine(opts?: { selfLinks?: boolean }): Graph`. Quan hệ `REQUIRES` thuộc ontology và trích dẫn khớp nguồn. Dấu `?` trên `selfLinks` đánh dấu thuộc tính tùy chọn. [API signatures](data/raw/graph-nexus-api-signatures.md) · [Bộ lọc](kb/graph_build.py)

## 6. GraphRAG

Ở `q11`, ba trang chuẩn **PDF Export**, **Security** và **Platforms and Dependencies** đều có mặt trong subgraph và trong top 6 của flat. Ba trang flat khác là **Architecture**, **Nexus Documentation** và **Chart Export**.

| Thử nghiệm q11, 2 hop              | Nút |  Cạnh | Nút trang | Trang chuẩn trong ngữ cảnh |
| ---------------------------------- | --: | ----: | --------: | -------------------------: |
| Có giới hạn hub                    | 216 |   506 |        57 |                        3/3 |
| Bỏ giới hạn hub, truy xuất offline | 383 | 1.114 |        99 |                        3/3 |

Bỏ giới hạn hub thêm 167 nút, 608 cạnh và 42 nút trang. Hàm `textualize()` tạo đúng cùng danh sách nguồn và cùng ngữ cảnh ở cả hai ca. Câu trả lời trong cache khớp với câu trả lời graph ở benchmark, đạt 0 điểm cho `q11`. [Điểm từng câu](out/benchmark.md#per-question-scores)

## 7. Benchmark

| System      | Accuracy | Gold-page recall | Latency (s) | LLM calls | Tokens in / out | Cost / q (USD) | Errors |
| ----------- | -------: | ---------------: | ----------: | --------: | --------------: | -------------: | -----: |
| closed_book |      38% |               0% |        1,65 |       1,0 |         51 / 86 |         0,0004 |      0 |
| flat        |      98% |              93% |        1,22 |       1,0 |        999 / 59 |         0,0010 |      0 |
| agentic     |      94% |              92% |        3,02 |       2,4 |     2.231 / 133 |         0,0013 |      0 |
| wiki        |      84% |              94% |        1,14 |       1,0 |      1.783 / 50 |         0,0016 |      0 |
| graph       |      84% |              96% |        1,27 |       1,0 |      2.444 / 56 |         0,0021 |      0 |
| hybrid      |      84% |             100% |        1,25 |       1,0 |      2.519 / 61 |         0,0022 |      0 |

1. Flat dẫn đầu hoặc đồng hạng trong 5 nhóm câu, gồm 100% ở nhóm `multi_hop`. Ở `q11`, wiki nêu cả hai mô tả về PDF export và đạt 1 điểm. Flat chỉ nêu phía PDFKit và đạt 0,5 điểm. Ở `q21`, flat đạt 1 điểm vì liệt kê đủ ngôn ngữ WebGL không hỗ trợ. Wiki, graph và hybrid đều ghi nhận recall 100% và đạt 0 điểm vì trả lời rằng tài liệu không đề cập. [Kết quả theo loại câu](out/benchmark.md#accuracy-by-question-type)
2. Ở `q03`, graph và hybrid đều có recall 100% và điểm 0. Hai hệ thống trả lời `adaptive`, tên một chế độ, cho câu hỏi về layout mặc định. Trang nguồn xác định layout mặc định là `organic`. [Trang Layout Basics](data/raw/graph-nexus-basics-layout-basics.md)
3. Chi phí/câu trước khi làm tròn là 0,0010132 USD cho flat, 0,0015640 USD cho wiki và 0,0020848 USD cho graph. Với `N` câu và chi phí/câu giữ ở mức đo được, chi phí tăng thêm so với flat là `0,2337 + 0,0005508 × N` USD cho wiki và `0,3882 + 0,0010716 × N` USD cho graph. Cả hai biểu thức đều dương với `N ≥ 0`, nên tổng chi phí của flat luôn thấp hơn trong phép so sánh này.
4. Điểm kiểm tra tay trùng điểm judge ở `q09` và `q24`, tương ứng **2/5 câu (40%)**. Judge cho điểm thấp hơn trong ba trường hợp gồm nhầm tên layout ở `q03`, thiếu một phía mâu thuẫn ở `q11` và từ chối câu có đáp án ở `q21`. Việc dùng chung model có thể làm điểm nhạy với văn phong của chính model đó. Mẫu 5 câu đo mức đồng thuận quan sát được. Cần chấm độc lập trên mẫu lớn hơn để đánh giá riêng thiên lệch này.

| Câu | System  | Dữ kiện cần đối chiếu                                                           | Điểm judge | Điểm kiểm tra tay |
| --- | ------- | ------------------------------------------------------------------------------- | ---------: | ----------------: |
| q03 | graph   | Trả `adaptive`. Nguồn ghi layout mặc định là `organic`.                         |          0 |               0.5 |
| q09 | agentic | Nêu đóng rồi mở lại. Đáp án chuẩn còn có quy tắc không mở combo trong map mode. |          1 |                 1 |
| q11 | flat    | Nêu phía PDFKit. Nguồn PDF Export mô tả bộ ghi tích hợp sẵn.                    |        0,5 |                 1 |
| q21 | hybrid  | Từ chối. Trang WebGL có danh sách ngôn ngữ được hỏi.                            |          0 |               0.5 |
| q24 | flat    | Từ chối câu hỏi giá license thuộc nhóm `unanswerable`.                          |          1 |                 1 |

5. Bootstrap theo cặp trên 25 câu, 1.000 mẫu có hoàn lại, seed 17. Chênh lệch flat trừ hybrid là +14 điểm phần trăm và khoảng phân vị 95% từ +4 đến +26 điểm phần trăm, nằm trên 0. Bộ câu hỏi có 25 câu và chỉ 1 câu `conflict`. Đây là số liệu của một lần chạy với generator và judge cùng model.

## 8. Khuyến nghị

Với bộ tài liệu SDK có cấu trúc tương tự, tôi sẽ bắt đầu bằng flat RAG dùng BM25 và chia đoạn theo heading. Trên 25 câu benchmark, cấu hình này đạt 98% accuracy, 93% gold-page recall và chi phí ước tính 0,0010 USD/câu. Tôi sẽ thử thêm wiki cho những chủ đề có tài liệu mâu thuẫn, vì ở `q11` wiki nêu được cả hai mô tả về PDFKit và đạt 1 điểm, so với 0,5 điểm của flat. Trước khi triển khai rộng, tôi sẽ kiểm chứng lựa chọn trên bộ câu hỏi lớn hơn từ tài liệu SDK thật, có thêm câu đa bước và câu về mâu thuẫn, rồi đối chiếu một mẫu kết quả với người chấm độc lập.
