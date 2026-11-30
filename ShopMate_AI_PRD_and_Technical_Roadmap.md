# ShopMate AI
## Product Requirements Document (PRD), Technical Architecture, and Implementation Roadmap

**Project type:** AI-powered shopping and product recommendation platform  
**Document status:** Initial baseline  
**Version:** 1.1  
**Last updated:** 30 November 2026
v
---

# 1. Product Overview

## 1.1. Product Summary

**ShopMate AI** adalah prototype website shopping yang menyediakan katalog produk dan AI Shopping Assistant. Pengguna dapat melihat, mencari, memfilter, memahami, dan membandingkan produk melalui website maupun percakapan menggunakan bahasa natural.

Chatbot menggunakan kombinasi:

- **LLM:** memahami pertanyaan dan menghasilkan jawaban.
- **RAG (Retrieval-Augmented Generation):** mengambil informasi relevan dari knowledge base produk sebelum LLM menjawab.
- **AI Agent:** menentukan dan menjalankan tools seperti pencarian produk, pengambilan detail, perbandingan, dan rekomendasi.

Project ini ditujukan sebagai portfolio untuk menunjukkan kemampuan full-stack dasar dan implementasi AI application, khususnya LLM integration, RAG, vector search, tool calling, API development, testing, dan deployment.

## 1.2. Problem Statement

Pengguna dapat mengalami kesulitan saat memilih produk karena:

1. Terlalu banyak pilihan.
2. Spesifikasi tersebar dan sulit dipahami.
3. Sulit membandingkan beberapa produk.
4. Pengguna belum tentu memahami istilah teknis.
5. Filter e-commerce biasa belum tentu memahami kebutuhan yang ditulis dengan bahasa natural.

ShopMate AI membantu pengguna menemukan produk yang sesuai dengan kebutuhan dan budget melalui katalog serta AI assistant yang menggunakan data produk sebagai sumber informasi.

## 1.3. Product Goals

| ID | Goal | Expected outcome |
|---|---|---|
| PG-01 | Menyediakan katalog produk | Pengguna dapat melihat, mencari, dan memfilter produk |
| PG-02 | Memahami kebutuhan pengguna | Chatbot memahami kategori, budget, dan preferensi |
| PG-03 | Mengimplementasikan RAG | Jawaban menggunakan informasi dari knowledge base |
| PG-04 | Mengimplementasikan AI Agent | Agent dapat memilih dan menjalankan tools |
| PG-05 | Memberikan rekomendasi | Produk yang ditampilkan sesuai kebutuhan |
| PG-06 | Menyediakan sumber jawaban | Rekomendasi terhubung ke produk yang benar-benar ada di katalog |
| PG-07 | Menyediakan demo publik | Aplikasi dapat diakses melalui URL deployment |

## 1.4. Target Users

**Primary users**
- Mahasiswa yang mencari laptop untuk kuliah atau programming.
- Pengguna yang ingin membeli smartphone sesuai budget.
- Pengguna yang ingin membandingkan beberapa produk.
- Pengguna yang membutuhkan penjelasan spesifikasi teknis.

**Secondary users**
- Recruiter dan technical interviewer yang ingin melihat implementasi AI application.
- Developer yang ingin mempelajari demonstrasi RAG dan AI Agent.

## 1.5. Product Category

Kategori utama adalah **Electronics & Gadgets**, dengan laptop sebagai fokus utama.

| Category | Initial target |
|---|---:|
| Laptop | 20 |
| Smartphone | 10 |
| Headphones | 5 |
| Accessories | 5 |
| **Total** | **40 products** |

Jumlah tersebut merupakan target awal, bukan batas permanen. Dataset dapat diperluas setelah pipeline dan evaluasi berjalan baik.

## 1.6. Product Scope

ShopMate AI merupakan **prototype shopping dan product recommendation**, bukan marketplace yang memproses transaksi nyata.

Fitur yang termasuk:
- Product catalog.
- Product search dan filtering.
- Product detail page.
- AI shopping assistant.
- RAG-based product question answering.
- AI Agent dengan tools.
- Product recommendation dan comparison.
- Conversation history sederhana.
- Public deployment.

Fitur yang tidak termasuk MVP:
- Login dan registrasi.
- Shopping cart.
- Checkout dan payment gateway.
- Order management.
- Real-time inventory.
- Pengiriman barang.
- User review.
- Admin dashboard kompleks.
- Fine-tuning LLM.
- Multi-agent orchestration.

---

# 2. Functional Requirements

Priority:
- **Must Have:** wajib tersedia untuk MVP.
- **Should Have:** penting, tetapi dapat dikerjakan setelah fitur inti berjalan.
- **Could Have:** peningkatan opsional.

## 2.1. Product Catalog

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Menampilkan daftar produk | Must Have |
| FR-02 | Menampilkan foto produk | Must Have |
| FR-03 | Menampilkan nama, harga, kategori, dan deskripsi | Must Have |
| FR-04 | Filter berdasarkan kategori | Must Have |
| FR-05 | Filter berdasarkan rentang harga | Must Have |
| FR-06 | Search produk berdasarkan nama atau keyword | Must Have |
| FR-07 | Menampilkan halaman detail produk | Must Have |
| FR-08 | Sort berdasarkan harga | Should Have |
| FR-09 | Menampilkan produk terkait | Could Have |

## 2.2. AI Shopping Assistant

| ID | Requirement | Priority |
|---|---|---|
| FR-10 | Chatbot menerima pertanyaan natural language | Must Have |
| FR-11 | Chatbot memahami konteks percakapan | Must Have |
| FR-12 | Chatbot menjawab berdasarkan product knowledge base | Must Have |
| FR-13 | Chatbot merekomendasikan produk | Must Have |
| FR-14 | Chatbot mencari produk berdasarkan budget | Must Have |
| FR-15 | Chatbot membandingkan produk | Must Have |
| FR-16 | Chatbot menampilkan referensi produk yang valid | Must Have |
| FR-17 | Chatbot menyatakan jika informasi tidak tersedia | Must Have |
| FR-18 | Chatbot mengajukan pertanyaan klarifikasi | Should Have |
| FR-19 | Chatbot menyimpan riwayat percakapan | Should Have |
| FR-20 | Chatbot menampilkan respons secara streaming | Could Have |

## 2.3. RAG System

| ID | Requirement | Priority |
|---|---|---|
| FR-21 | Product data diubah menjadi documents | Must Have |
| FR-22 | Documents diproses menjadi embeddings | Must Have |
| FR-23 | Embeddings disimpan dalam vector database | Must Have |
| FR-24 | User query diubah menjadi embedding | Must Have |
| FR-25 | Sistem melakukan vector similarity search | Must Have |
| FR-26 | Sistem mengambil metadata dan detail produk | Must Have |
| FR-27 | Retrieved context digunakan untuk menghasilkan jawaban | Must Have |
| FR-28 | Sistem mengembalikan product references | Must Have |
| FR-29 | Sistem dapat menggabungkan semantic search dan metadata filtering | Should Have |

## 2.4. AI Agent

| ID | Requirement | Priority |
|---|---|---|
| FR-30 | Agent dapat menggunakan product search tool | Must Have |
| FR-31 | Agent dapat menggunakan semantic search tool | Must Have |
| FR-32 | Agent dapat menggunakan product detail tool | Must Have |
| FR-33 | Agent dapat menggunakan comparison tool | Must Have |
| FR-34 | Agent dapat menggunakan recommendation tool | Must Have |
| FR-35 | Agent menentukan tool berdasarkan kebutuhan pengguna | Must Have |
| FR-36 | Agent membatasi jumlah iterasi tool calling | Must Have |
| FR-37 | Agent mencatat tool call untuk debugging/evaluation | Should Have |

---

# 3. User Stories and Acceptance Criteria

| ID | User story | Expected result / acceptance criteria |
|---|---|---|
| US-01 | Sebagai pengguna, saya ingin mencari laptop di bawah Rp15 juta | Hanya produk yang memenuhi batas harga ditampilkan sebagai hasil yang sesuai |
| US-02 | Saya ingin laptop untuk programming | Sistem menemukan kandidat berdasarkan kebutuhan dan atribut produk |
| US-03 | Saya ingin membandingkan dua laptop | Sistem menampilkan perbandingan atribut dari database |
| US-04 | Saya ingin mengetahui kelebihan suatu laptop | Jawaban menggunakan informasi yang tersedia |
| US-05 | Saya ingin rekomendasi berdasarkan kebutuhan | Sistem memberikan produk dan alasan rekomendasi |
| US-06 | Saya ingin mengetahui apakah laptop cocok untuk machine learning | Sistem menjelaskan kemampuan dan keterbatasan berdasarkan spesifikasi yang tersedia |
| US-07 | Saya bertanya tentang produk yang tidak ada | Chatbot menyatakan produk/informasi tidak ditemukan |
| US-08 | Saya ingin membuka produk rekomendasi | Product card mengarah ke detail produk dengan ID/slug yang benar |

---

# 4. Business Rules and AI Guardrails

1. Informasi produk harus berasal dari database atau product documents yang terkait dengan database.
2. Chatbot tidak boleh mengarang harga, RAM, processor, GPU, storage, atau spesifikasi lain.
3. Jika informasi tidak tersedia, chatbot harus menyatakan bahwa informasi tersebut belum tersedia.
4. Produk yang direkomendasikan wajib memiliki `product_id` valid.
5. Filter budget harus dijalankan oleh backend/database, bukan hanya mengandalkan instruksi prompt.
6. Perbandingan numerik harus dilakukan menggunakan data terstruktur di backend.
7. Chatbot harus menjelaskan alasan rekomendasi berdasarkan atribut yang tersedia.
8. Jika tidak ada produk yang sesuai, chatbot harus menyampaikan bahwa tidak ada hasil yang memenuhi kriteria.
9. LLM tidak boleh menjalankan SQL bebas. Agent hanya dapat memanggil tools yang telah didefinisikan dan divalidasi.
10. Batasi jumlah tool calls/iterations agar agent tidak mengalami loop.
11. Jawaban harus membedakan fakta produk dari interpretasi atau saran.
12. Data produk simulasi harus ditandai sebagai data simulasi pada dokumentasi atau interface yang relevan.

---

# 5. Non-Functional Requirements

| ID | Requirement | Description |
|---|---|---|
| NFR-01 | Performance | Halaman web responsif dan API memiliki waktu respons wajar |
| NFR-02 | Reliability | Backend menangani error dan timeout dengan baik |
| NFR-03 | Security | API keys dan service-role credentials tidak terekspos ke browser |
| NFR-04 | Maintainability | Frontend, API, RAG, dan agent memiliki pemisahan tanggung jawab |
| NFR-05 | Accuracy | Jawaban produk harus grounded pada data |
| NFR-06 | Usability | Interface mudah dipahami dan digunakan |
| NFR-07 | Availability | Website dapat diakses melalui deployment publik |
| NFR-08 | Compatibility | Website mendukung browser desktop dan mobile modern |
| NFR-09 | Observability | Error, retrieval results, dan tool calls dapat diperiksa saat development |

## 5.1. Initial Success Metrics

Target berikut adalah kriteria evaluasi internal MVP, bukan klaim performa sebelum pengujian.

| Metric | Initial target |
|---|---:|
| Product dataset | 40 products |
| Retrieval Precision@5 | ≥ 0.80 pada test set |
| Core user scenarios | 8/8 berhasil |
| Product reference validity | 100% pada test set |
| Incorrect product attributes | 0 pada test set |
| Agent tool selection | Dievaluasi dengan test cases |
| Public deployment | Berhasil diakses |

---

# 6. Technology Stack

## 6.1. Frontend — No Framework

Frontend menggunakan **HTML5, CSS3, dan Vanilla JavaScript**. Tidak menggunakan React, Next.js, Vue, Angular, atau framework frontend lainnya.

| Technology | Purpose |
|---|---|
| HTML5 | Struktur halaman |
| CSS3 | Styling, layout, responsive design |
| Vanilla JavaScript (ES Modules) | Interaksi, DOM manipulation, state sederhana |
| Fetch API | Komunikasi dengan FastAPI |
| CSS Media Queries | Responsive layout |
| Lucide static icons atau inline SVG | Icon interface, bila diperlukan |

Alasan:
- Cocok untuk membangun pemahaman dasar web development.
- Tidak memerlukan proses build frontend yang kompleks.
- Dapat di-host sebagai static website di Vercel.
- Semua fitur MVP dapat dibuat dengan JavaScript dan REST API.

Konsekuensi:
- Routing halaman, reusable UI, dan state dikelola secara manual.
- Gunakan ES Modules agar JavaScript tetap terorganisasi.
- Hindari menulis seluruh logic dalam satu file.
- Untuk MVP, gunakan pendekatan multi-page website sederhana.

## 6.2. Backend and AI

| Technology | Purpose |
|---|---|
| Python 3.11+ | Bahasa backend dan AI |
| FastAPI | REST API |
| Pydantic | Request/response validation |
| Supabase Python client | Akses database |
| Google Gen AI SDK | Integrasi Gemini LLM dan embedding |
| pytest | Automated testing |
| httpx | HTTP client dan API testing |

## 6.3. Database and Retrieval

| Technology | Purpose |
|---|---|
| Supabase | Managed PostgreSQL |
| PostgreSQL | Relational product/conversation data |
| pgvector | Vector storage dan similarity search |
| JSONB | Flexible product specifications dan metadata |

## 6.4. Deployment and Version Control

| Technology | Purpose |
|---|---|
| Vercel | Static frontend hosting |
| Render | FastAPI backend hosting |
| GitHub | Version control dan source repository |

## 6.5. AI Architecture Decisions

- Mulai dengan satu LLM provider agar implementasi lebih sederhana.
- Gunakan model embedding yang sama untuk product documents dan user queries.
- Catat nama model dan dimensi embedding.
- Gunakan native function/tool calling sebelum mempertimbangkan agent framework.
- Jangan menggunakan multi-agent pada MVP.
- Jangan melakukan fine-tuning; RAG sudah sesuai untuk knowledge base produk yang dapat berubah.
- LLM digunakan untuk pemahaman bahasa dan penjelasan, sedangkan filter harga dan perhitungan spesifikasi dilakukan oleh backend.

**Model provider note:** nama model LLM dan embedding harus dipilih berdasarkan model yang tersedia, dokumentasi, dimensi output, batas penggunaan, dan harga pada saat implementasi. Jangan mengunci dimensi vector database sebelum model embedding dipastikan.

---

# 7. System Architecture

## 7.1. High-Level Architecture

```text
                         USER
                           |
                           v
             HTML + CSS + VANILLA JAVASCRIPT
             - Homepage
             - Product Catalog
             - Product Detail
             - Chat Interface
                           |
                     Fetch API / HTTPS
                           |
                           v
                    FASTAPI BACKEND
              - REST API / Validation
              - Product Services
              - Conversation Services
                           |
                           v
                       AI AGENT
              - Intent Understanding
              - Tool Selection
              - Tool Execution
              - Final Response
                    /          \
                   /            \
                  v              v
             RAG PIPELINE     AGENT TOOLS
             - Embedding      - Search Products
             - Retrieval      - Product Details
             - Context        - Compare Products
                              - Recommend Products
                  \              /
                   \            /
                    v          v
                 SUPABASE POSTGRESQL
                 - Products
                 - Product Documents
                 - Embeddings (pgvector)
                 - Conversations
                 - Messages

                    GEMINI API
              - LLM Inference
              - Embedding Generation
```

Agent dapat memilih tool sesuai kebutuhan. Tidak setiap pertanyaan harus menjalankan seluruh RAG pipeline. Pencarian harga dan atribut terstruktur dapat menggunakan SQL, sedangkan pertanyaan semantik dapat menggunakan retrieval.

## 7.2. AI Agent Workflow Example

User query:

> "Saya mencari laptop untuk programming dan machine learning dengan budget maksimal Rp15 juta dan RAM minimal 16 GB."

Workflow:

1. Backend menerima pesan.
2. LLM memahami kategori, budget, RAM minimum, dan tujuan penggunaan.
3. Agent memilih `search_products` dan/atau `semantic_product_search`.
4. Backend menjalankan filter harga dan RAM melalui query terstruktur.
5. Retrieval mengambil dokumen relevan untuk kandidat yang ditemukan.
6. LLM menyusun rekomendasi dari hasil tool.
7. Backend memvalidasi product IDs pada output.
8. Frontend menampilkan jawaban dan product cards.

## 7.3. Agent Tools

| Tool | Function |
|---|---|
| `search_products` | Pencarian dengan filter kategori, harga, brand, dan atribut |
| `semantic_product_search` | Pencarian berdasarkan makna query |
| `get_product_details` | Mengambil detail satu produk |
| `compare_products` | Membandingkan beberapa produk |
| `recommend_products` | Menghasilkan kandidat berdasarkan kebutuhan |
| `get_product_faq` | Mengambil informasi FAQ jika tersedia |

Tool harus mempunyai input schema yang tervalidasi. Tool tidak boleh menerima SQL mentah dari LLM.

---

# 8. RAG Architecture

## 8.1. Offline Ingestion Pipeline

Proses berjalan saat produk pertama kali dimasukkan atau informasi produk berubah.

```text
Product Dataset (JSON)
        |
        v
Data Validation & Cleaning
        |
        v
Product Document Builder
        |
        v
Embedding Model
        |
        v
Supabase pgvector
```

## 8.2. Online Retrieval Pipeline

```text
User Query
    |
    v
Query Embedding
    |
    v
Vector Similarity Search
    |
    v
Retrieve Top-K Documents
    |
    v
Fetch Product Data / Metadata
    |
    v
LLM + Retrieved Context
    |
    v
Grounded Answer + Product References
```

## 8.3. Product Document Example

Contoh data simulasi:

```json
{
  "product_id": "LAP-001",
  "name": "AeroBook Pro 15",
  "category": "Laptop",
  "price": 12999000,
  "processor": "AMD Ryzen 7",
  "ram_gb": 16,
  "storage_gb": 512,
  "gpu": "NVIDIA RTX 4050",
  "description": "Laptop simulasi untuk programming, content creation, dan eksperimen machine learning."
}
```

Contoh document text:

```text
Product: AeroBook Pro 15
Category: Laptop
Price: Rp12.999.000

Specifications:
- Processor: AMD Ryzen 7
- RAM: 16GB
- Storage: 512GB SSD
- GPU: NVIDIA RTX 4050

Description:
Laptop simulasi untuk programming,
content creation, dan eksperimen machine learning.

Suitable for:
- Programming
- Data Science
- Beginner Machine Learning
- Content Creation
```

Data di atas adalah contoh produk fiktif, bukan produk atau spesifikasi penjualan nyata.

## 8.4. Retrieval Strategy

Gunakan pendekatan gabungan:

- **SQL filtering:** harga, RAM minimum, kategori, brand, storage.
- **Semantic search:** tujuan penggunaan, preferensi, deskripsi, dan kebutuhan yang ditulis dengan bahasa natural.
- **Keyword search:** nama produk, model, dan istilah spesifik.
- **Ranking:** mengurutkan kandidat berdasarkan relevansi dan kesesuaian kebutuhan.

Jangan mengandalkan vector similarity untuk filter numerik yang harus tepat.

---

# 9. Database Design

Database utama menggunakan Supabase PostgreSQL.

## 9.1. `products`

| Column | Type | Description |
|---|---|---|
| id | TEXT | Primary key |
| name | TEXT | Product name |
| slug | TEXT | Unique URL slug |
| brand | TEXT | Brand |
| category | TEXT | Category |
| price | BIGINT | Price in IDR |
| description | TEXT | Description |
| image_url | TEXT | Image path/URL |
| specifications | JSONB | Category-specific attributes |
| suitable_for | TEXT[] | Use cases |
| created_at | TIMESTAMPTZ | Created time |
| updated_at | TIMESTAMPTZ | Updated time |

Contoh `specifications`:

```json
{
  "processor": "AMD Ryzen 7",
  "ram_gb": 16,
  "storage_gb": 512,
  "gpu": "NVIDIA RTX 4050",
  "display_size": 15.6,
  "display_resolution": "1920x1080",
  "weight_kg": 2.1
}
```

## 9.2. `product_documents`

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| product_id | TEXT | Foreign key to products |
| content | TEXT | Document content |
| embedding | VECTOR(D) | Embedding vector; D follows selected model |
| metadata | JSONB | Additional metadata |
| content_hash | TEXT | Detect document changes |
| created_at | TIMESTAMPTZ | Created time |

One product may initially have one document. Multiple documents per product can be introduced later for separate descriptions, specifications, and FAQs.

## 9.3. `conversations`

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| session_id | UUID | Anonymous session identifier |
| created_at | TIMESTAMPTZ | Created time |

## 9.4. `messages`

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| role | TEXT | `user` or `assistant` |
| content | TEXT | Message content |
| metadata | JSONB | Product references and tool-call metadata |
| created_at | TIMESTAMPTZ | Created time |

## 9.5. Database Security

- Backend menggunakan Supabase service-role credential hanya di server.
- Service-role key tidak boleh diletakkan pada JavaScript frontend.
- Aktifkan dan konfigurasi Row Level Security sesuai kebutuhan.
- Jangan membuka akses write database secara publik.
- Validasi semua input API.
- Batasi akses conversation berdasarkan session identifier yang sesuai dengan desain aplikasi.

---

# 10. Dataset and Product Image Strategy

## 10.1. Product Dataset

Dataset awal disimpan dalam JSON sebelum diimpor ke database.

```text
data/
└── products/
    ├── laptops.json
    ├── smartphones.json
    ├── headphones.json
    └── accessories.json
```

Setiap produk minimal mempunyai:
- ID.
- Name.
- Slug.
- Brand.
- Category.
- Price.
- Description.
- Image path/URL.
- Specifications.
- Suitable-for tags.
- Source/license note.
- Data type (simulated atau sourced).

## 10.2. Product Image Strategy

Strategi utama yang disarankan adalah **menggunakan gambar original hasil generasi AI untuk produk fiktif**.

Keuntungan:
- Tidak bergantung pada foto marketplace.
- Konsistensi visual lebih mudah dijaga.
- Tidak perlu mengklaim gambar generik sebagai foto produk bermerek tertentu.
- Risiko penggunaan foto pihak ketiga dapat dikurangi.

Alternatif:
- Wikimedia Commons.
- Pexels.
- Sumber gambar lain yang lisensinya secara eksplisit mengizinkan penggunaan yang direncanakan.

Sebelum menggunakan gambar pihak ketiga:
1. Periksa lisensi aset secara individual.
2. Pastikan lisensi mengizinkan penggunaan pada portfolio publik.
3. Catat URL sumber dan informasi atribusi.
4. Jangan menganggap gambar yang dapat diakses publik otomatis bebas hak cipta.

Untuk produk simulasi, gunakan brand fiktif dan tandai spesifikasi/harga sebagai data simulasi. Jangan memasangkan gambar generik dengan klaim bahwa itu merupakan foto model produk bermerek tertentu.

## 10.3. Image Storage

Simpan gambar lokal dalam frontend:

```text
frontend/
└── assets/
    └── images/
        ├── laptops/
        ├── smartphones/
        ├── headphones/
        └── accessories/
```

Gunakan nama file konsisten dengan product ID, misalnya `LAP-001.webp`.

---

# 11. API Design

Base path:

```text
/api/v1
```

## 11.1. Product Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/products` | List products |
| GET | `/products/{id}` | Product detail |
| GET | `/products/search` | Search products |
| GET | `/categories` | List categories |

Contoh:

```http
GET /api/v1/products?category=Laptop
GET /api/v1/products?min_price=5000000&max_price=15000000
GET /api/v1/products/search?q=gaming+laptop
```

## 11.2. Chat Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/chat` | Send message to AI Agent |
| GET | `/chat/{conversation_id}` | Get conversation history |
| GET | `/health` | Health check |

Contoh request:

```json
{
  "conversation_id": null,
  "message": "Find me a laptop under 15 million for programming"
}
```

Contoh response konseptual:

```json
{
  "conversation_id": "uuid",
  "message": "I found suitable laptops for your needs.",
  "products": [
    {
      "id": "LAP-001",
      "name": "AeroBook Pro 15",
      "price": 12999000,
      "image_url": "/assets/images/laptops/LAP-001.webp",
      "slug": "aerobook-pro-15"
    }
  ],
  "sources": [
    {
      "product_id": "LAP-001",
      "name": "AeroBook Pro 15"
    }
  ]
}
```

Response final perlu divalidasi dengan Pydantic. Jangan mengandalkan JSON yang dihasilkan LLM tanpa validasi.

---

# 12. Frontend Architecture — Vanilla HTML, CSS, JavaScript

## 12.1. Frontend Pages

| Page | File | Purpose |
|---|---|---|
| Homepage | `index.html` | Landing page dan featured products |
| Product Catalog | `products.html` | Daftar, search, filter, dan sort produk |
| Product Detail | `product-detail.html` | Detail produk |
| AI Assistant | `chat.html` | Chat interface |

## 12.2. Frontend Folder Structure

```text
frontend/
│
├── index.html
│
├── pages/
│   ├── products.html
│   ├── product-detail.html
│   └── chat.html
│
├── css/
│   ├── style.css
│   ├── products.css
│   ├── product-detail.css
│   ├── chatbot.css
│   └── responsive.css
│
├── js/
│   ├── config.js
│   ├── api.js
│   ├── main.js
│   │
│   ├── products/
│   │   ├── product-list.js
│   │   ├── product-detail.js
│   │   └── product-filter.js
│   │
│   └── chatbot/
│       ├── chat.js
│       ├── chat-ui.js
│       └── chat-history.js
│
└── assets/
    └── images/
```

## 12.3. Frontend Responsibilities

| Feature | Implementation |
|---|---|
| Page structure | HTML |
| Styling and layout | CSS |
| Responsive behavior | CSS media queries |
| Product rendering | Vanilla JavaScript DOM |
| Product filtering | JavaScript + backend query parameters |
| Product detail | JavaScript + API |
| Chat interface | JavaScript DOM |
| API requests | Fetch API |
| Conversation state | JavaScript state + backend |
| Product cards in chat | JavaScript DOM rendering |

## 12.4. JavaScript Organization

Gunakan ES Modules:

```html
<script type="module" src="/js/main.js"></script>
```

Pisahkan:
- API communication.
- UI rendering.
- Product page logic.
- Chat logic.
- Configuration.

Hindari:
- Satu file JavaScript yang memuat seluruh aplikasi.
- Menaruh API keys pada frontend.
- Memasukkan data produk production secara permanen ke array hardcoded.
- Menggunakan `innerHTML` untuk memasukkan teks pengguna tanpa sanitasi/escaping yang sesuai.

Untuk local development, jalankan static server (misalnya Live Server atau Python HTTP server), bukan membuka HTML langsung dengan `file://`, agar ES Modules dan Fetch API bekerja sesuai origin.

---

# 13. Technical Implementation Roadmap

Roadmap dibagi menjadi 16 steps dalam 5 fase. Setiap step harus diuji sebelum melanjutkan ke step berikutnya.

## Phase 1 — Project Foundation

### Step 1. Project Initialization and Repository Setup

**Objective:** menyiapkan repository dan development environment.

Persiapan:
- Git.
- Python 3.11+.
- Node.js tidak wajib untuk frontend vanilla, tetapi boleh dipasang untuk tooling bila diperlukan.
- VS Code.
- GitHub account.
- Supabase account.
- Vercel account.
- Render account.
- LLM provider API key.

Buat repository:

```bash
mkdir shopmate-ai
cd shopmate-ai
git init
```

Buat struktur awal:

```text
shopmate-ai/
├── frontend/
├── backend/
├── data/
│   └── products/
├── docs/
├── README.md
└── .gitignore
```

Contoh `.gitignore`:

```gitignore
# Python
__pycache__/
*.pyc
.venv/
venv/

# Environment
.env
.env.*
!.env.example

# IDE and OS
.vscode/
.idea/
.DS_Store
Thumbs.db
```

Task:
1. Buat repository GitHub `shopmate-ai`.
2. Hubungkan repository lokal.
3. Buat initial commit.
4. Gunakan branch `main` sebagai branch utama.
5. Simpan semua API keys di environment variables, bukan source code.

**Expected output:** repository siap dan struktur dasar tersedia.

### Step 2. Frontend Initialization — HTML, CSS, Vanilla JavaScript

**Objective:** menyiapkan struktur static website tanpa frontend framework.

Buat struktur:

```text
frontend/
├── index.html
├── pages/
│   ├── products.html
│   ├── product-detail.html
│   └── chat.html
├── css/
│   ├── style.css
│   ├── products.css
│   ├── chatbot.css
│   └── responsive.css
├── js/
│   ├── config.js
│   ├── api.js
│   ├── main.js
│   ├── products/
│   └── chatbot/
└── assets/
    └── images/
```

Task:
1. Buat HTML skeleton untuk semua halaman.
2. Buat navigation bar dan footer sederhana.
3. Buat CSS global dan responsive baseline.
4. Hubungkan JavaScript menggunakan `type="module"`.
5. Jalankan frontend dengan local static server.
6. Pastikan semua halaman dapat dibuka dan navigasi bekerja.

Tidak perlu memasang React, Next.js, Vue, Angular, atau bundler untuk MVP.

**Expected output:** halaman HTML dapat dibuka melalui local server dan navigasi dasar bekerja.

### Step 3. Backend Initialization — FastAPI

**Objective:** menyiapkan Python backend.

Masuk ke backend:

```bash
cd backend
python -m venv .venv
```

Aktifkan di Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependency awal:

```bash
pip install fastapi "uvicorn[standard]" pydantic pydantic-settings python-dotenv supabase google-genai httpx pytest
pip freeze > requirements.txt
```

Struktur awal:

```text
backend/
├── app/
│   ├── main.py
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── repositories/
├── tests/
├── .env.example
├── requirements.txt
└── Dockerfile
```

Contoh `app/main.py`:

```python
from fastapi import FastAPI

app = FastAPI(
    title="ShopMate AI API",
    description="AI-powered product recommendation API",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "ShopMate AI API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}
```

Jalankan:

```bash
uvicorn app.main:app --reload
```

Periksa:
- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

**Expected output:** FastAPI berjalan dan Swagger UI dapat diakses.

---

## Phase 2 — Product and Database

### Step 4. Product Dataset Preparation

**Objective:** menyiapkan data produk sebagai sumber utama katalog dan knowledge base.

Target awal:
- 20 laptop.
- 10 smartphone.
- 5 headphones.
- 5 accessories.

Setiap produk minimal memiliki:
- Product ID.
- Name.
- Slug.
- Brand.
- Category.
- Price.
- Description.
- Image path/URL.
- Specifications.
- Suitable-for tags.
- Source/license note.
- Data type (simulated atau sourced).

Contoh data:

```json
{
  "id": "LAP-001",
  "name": "AeroBook Pro 15",
  "slug": "aerobook-pro-15",
  "brand": "AeroTech",
  "category": "Laptop",
  "price": 12999000,
  "description": "A simulated laptop for programming and content creation.",
  "image_url": "/assets/images/laptops/LAP-001.webp",
  "specifications": {
    "processor": "AMD Ryzen 7",
    "ram_gb": 16,
    "storage_gb": 512,
    "gpu": "NVIDIA RTX 4050"
  },
  "suitable_for": [
    "Programming",
    "Machine Learning",
    "Content Creation"
  ],
  "source_type": "fictional_simulated_data"
}
```

Semua contoh di atas merupakan data fiktif.

Task:
1. Tentukan kategori dan atribut produk.
2. Buat file JSON per kategori.
3. Siapkan gambar original atau gambar dengan lisensi yang sesuai.
4. Buat script validasi dataset.
5. Validasi ID duplikat, harga, kategori, field wajib, dan image path.
6. Tandai data simulasi.

**Expected output:** dataset awal valid dan gambar produk tersedia.

### Step 5. Supabase Database Setup

**Objective:** menyiapkan PostgreSQL dan pgvector.

Task:
1. Buat project di Supabase.
2. Simpan database credentials.
3. Aktifkan extension:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

4. Buat tabel `products`:

```sql
CREATE TABLE products (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    brand TEXT NOT NULL,
    category TEXT NOT NULL,
    price BIGINT NOT NULL,
    description TEXT NOT NULL,
    image_url TEXT,
    specifications JSONB NOT NULL DEFAULT '{}',
    suitable_for TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

5. Buat tabel `product_documents` setelah model embedding dipilih. Dimensi vector harus mengikuti output model:

```sql
CREATE TABLE product_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id TEXT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding VECTOR(D),
    metadata JSONB DEFAULT '{}',
    content_hash TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

`VECTOR(D)` adalah placeholder. Ganti `D` dengan dimensi embedding yang benar sebelum menjalankan SQL.

6. Buat tabel `conversations`:

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

7. Buat tabel `messages`:

```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL
        REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

8. Siapkan environment variables di backend:

```env
SUPABASE_URL=
SUPABASE_SERVICE_ROLE_KEY=
GEMINI_API_KEY=
LLM_MODEL=
EMBEDDING_MODEL=
```

9. Konfigurasikan RLS dan akses database dengan aman. Service-role key hanya digunakan backend.

**Expected output:** database dan tabel siap digunakan.

### Step 6. Product Backend API

**Objective:** menyediakan API untuk frontend.

Endpoint:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/products` | List products |
| GET | `/api/v1/products/{id}` | Product detail |
| GET | `/api/v1/products/search` | Search products |
| GET | `/api/v1/categories` | List categories |
| GET | `/api/v1/health` | Health check |

Contoh:

```http
GET /api/v1/products?category=Laptop
GET /api/v1/products?min_price=5000000&max_price=15000000
GET /api/v1/products/search?q=gaming+laptop
```

Task:
1. Buat Pydantic response schemas.
2. Buat product repository untuk akses Supabase.
3. Buat product service untuk business logic.
4. Buat API routes.
5. Tambahkan pagination dan validasi query parameters.
6. Uji melalui Swagger UI.
7. Pastikan produk yang tidak ditemukan menghasilkan HTTP 404.

**Expected output:** frontend dapat mengambil data produk dari database melalui API.

---

## Phase 3 — RAG Implementation

### Step 7. Document Ingestion Pipeline

**Objective:** mengubah data produk menjadi documents.

Buat struktur:

```text
backend/app/rag/
├── __init__.py
├── document_builder.py
├── ingestion.py
├── embedding.py
└── retriever.py

backend/scripts/
├── import_products.py
└── ingest_documents.py
```

Task:
1. Buat `import_products.py` untuk memasukkan JSON ke tabel products.
2. Buat `build_product_document(product)` untuk mengubah atribut produk menjadi teks.
3. Buat metadata berisi product ID, kategori, brand, dan atribut penting.
4. Buat ingestion script.
5. Gunakan content hash untuk mendeteksi dokumen yang berubah.
6. Hindari membuat embedding ulang jika konten tidak berubah.

Contoh fungsi:

```python
def build_product_document(product: dict) -> str:
    specs = product.get("specifications", {})

    return f"""
    Product: {product['name']}
    Category: {product['category']}
    Brand: {product['brand']}
    Price: {product['price']}
    Description: {product['description']}
    Specifications: {specs}
    Suitable for: {product.get('suitable_for', [])}
    """
```

**Expected output:** setiap produk memiliki document text yang siap di-embedding.

### Step 8. Embedding Generation

**Objective:** mengubah product documents menjadi vector representation.

Gunakan embedding API dari provider yang dipilih. Pastikan model dan dimensi output sudah diverifikasi dari dokumentasi provider.

Buat fungsi:

```python
def generate_embedding(text: str) -> list[float]:
    """
    Generate embedding using the configured provider.
    Validate output dimension and numeric values.
    """
    ...
```

Task:
1. Implementasikan provider client.
2. Generate embedding untuk product documents.
3. Validasi output berupa angka dan tidak mengandung NaN/infinity.
4. Validasi dimensi konsisten.
5. Simpan embedding ke Supabase.
6. Catat model embedding yang digunakan.
7. Pastikan query embedding menggunakan model yang sama.

**Expected output:** embeddings tersimpan dan dapat dibaca dari database.

### Step 9. Vector Search and RAG Retrieval

**Objective:** mencari produk berdasarkan makna pertanyaan pengguna.

Buat fungsi:

```python
def retrieve_products(query: str, top_k: int = 5):
    ...
```

Alur:
1. Terima user query.
2. Generate query embedding.
3. Panggil PostgreSQL RPC function.
4. Jalankan cosine similarity search.
5. Ambil top-K documents.
6. Hubungkan hasil dengan product data.
7. Kembalikan dokumen, metadata, dan similarity score.

Contoh SQL konseptual:

```sql
SELECT
    product_id,
    content,
    1 - (embedding <=> query_embedding) AS similarity
FROM product_documents
ORDER BY embedding <=> query_embedding
LIMIT 5;
```

`query_embedding` harus menjadi parameter function, bukan variabel SQL yang tidak didefinisikan.

Task:
1. Buat PostgreSQL function untuk vector search.
2. Integrasikan RPC dari Python.
3. Uji beberapa query.
4. Periksa apakah hasil retrieval relevan.
5. Tambahkan metadata filtering.
6. Setelah semantic search stabil, pertimbangkan hybrid search (semantic + keyword + SQL filters).

Contoh test query:
- Laptop untuk programming.
- Laptop untuk machine learning.
- Smartphone dengan baterai besar.
- Headphone untuk meeting.

**Expected output:** semantic retrieval bekerja dan hasilnya dapat dievaluasi.

---

## Phase 4 — LLM and AI Agent

### Step 10. LLM Integration and Prompt Engineering

**Objective:** mengintegrasikan LLM dengan retrieved context.

Buat struktur:

```text
backend/app/ai/
├── llm_client.py
├── prompts.py
└── response_generator.py
```

Task:
1. Buat wrapper untuk provider LLM.
2. Konfigurasikan model melalui environment variables.
3. Buat system prompt.
4. Buat context injection dari hasil retrieval.
5. Validasi output dan product references.
6. Tangani timeout, rate limit, dan provider errors.

Contoh system prompt:

```text
You are ShopMate AI, an AI shopping assistant.

Responsibilities:
- Help users find suitable products.
- Explain product specifications.
- Compare available products.
- Recommend products based on user needs.

Rules:
- Use the provided product context.
- Never invent product specifications or prices.
- If information is unavailable, say so.
- Only recommend products that exist in the catalog.
- Always reference valid product IDs.
- Explain recommendations using available product attributes.
- Ask clarification questions when necessary.
```

**Expected output:** LLM dapat menjawab dengan grounded context dan menyatakan jika informasi tidak tersedia.

### Step 11. AI Agent and Tool Calling

**Objective:** membuat LLM dapat memilih dan menjalankan backend tools.

Buat struktur:

```text
backend/app/agent/
├── agent.py
├── tools.py
├── tool_executor.py
├── state.py
└── schemas.py
```

Tools awal:

**1. `search_products`**

```json
{
  "category": "Laptop",
  "max_price": 15000000,
  "min_ram": 16
}
```

**2. `semantic_product_search`**

```json
{
  "query": "Laptop untuk programming dan machine learning",
  "top_k": 5
}
```

**3. `get_product_details`**

```json
{
  "product_id": "LAP-001"
}
```

**4. `compare_products`**

```json
{
  "product_ids": ["LAP-001", "LAP-002"]
}
```

**5. `recommend_products`**

```json
{
  "requirements": {
    "category": "Laptop",
    "budget": 15000000,
    "purpose": ["Machine Learning"]
  }
}
```

Task:
1. Definisikan tool schemas.
2. Hubungkan tools ke fungsi backend.
3. Integrasikan native function calling dari provider.
4. Buat tool executor.
5. Batasi jumlah iterasi.
6. Validasi setiap tool input.
7. Validasi product IDs pada tool output.
8. Simpan log tool calls untuk debugging dan evaluation.

**Expected output:** Agent dapat memilih tools yang sesuai dan menyusun final response dari hasil eksekusi tools.

### Step 12. Chat API and Frontend Integration

**Objective:** menghubungkan chatbot frontend dengan AI Agent.

Endpoint utama:

```http
POST /api/v1/chat
```

Contoh request:

```json
{
  "conversation_id": null,
  "message": "Find me a laptop under 15 million"
}
```

Task backend:
1. Validasi request.
2. Buat atau lanjutkan conversation.
3. Simpan user message.
4. Jalankan agent.
5. Simpan assistant response.
6. Validasi product references.
7. Kembalikan structured response.

Task frontend:
1. Buat chat input dan send button.
2. Buat user dan assistant message bubbles.
3. Buat loading dan error state.
4. Render product recommendation cards.
5. Simpan conversation ID pada browser.
6. Ambil conversation history dari backend jika diperlukan.
7. Pastikan user text ditampilkan secara aman.

Buat file:

```text
frontend/js/chatbot/
├── chat.js
├── chat-ui.js
└── chat-history.js
```

Streaming menggunakan SSE dapat ditambahkan setelah request/response biasa stabil.

**Expected output:** pengguna dapat chat dengan agent dan melihat product cards dari response API.

---

## Phase 5 — Completion, Testing, and Deployment

### Step 13. Frontend Completion

**Objective:** menyelesaikan pengalaman shopping website.

Homepage:
- Navbar.
- Hero section.
- Search bar.
- Featured products.
- Category navigation.
- AI assistant call-to-action.
- Footer.

Product catalog:
- Product grid.
- Category filter.
- Price filter.
- Search.
- Sort by price.
- Pagination atau load more.

Product detail:
- Product image.
- Product name.
- Price.
- Description.
- Full specifications.
- Suitable-for information.
- Related products (optional).
- Ask AI about this product.

Chat:
- Message bubbles.
- Suggested questions.
- Product cards.
- Comparison display.
- Conversation history.
- Loading dan error state.

Responsive testing:
- Desktop.
- Tablet.
- Mobile.

**Expected output:** seluruh halaman utama website berfungsi dan konsisten.

### Step 14. Testing and Evaluation

**Objective:** mengevaluasi kualitas aplikasi dan AI components.

#### Backend tests

Gunakan pytest untuk:
- Product API.
- Database repository.
- Embedding validation.
- Retrieval.
- Tool execution.
- Chat endpoint.

#### RAG evaluation

Siapkan 20–30 test queries beserta relevant product IDs.

Metrik:
- Precision@K.
- Recall@K.
- Mean Reciprocal Rank (MRR).
- Retrieval latency.

Contoh:

`Precision@5 = relevant retrieved products / 5`

Jika 4 dari 5 hasil relevan, Precision@5 = 0.8.

#### Agent evaluation

| User query | Expected tool |
|---|---|
| Cari laptop di bawah 15 juta | `search_products` |
| Laptop yang cocok untuk AI? | `semantic_product_search` |
| Jelaskan LAP-001 | `get_product_details` |
| Bandingkan LAP-001 dan LAP-002 | `compare_products` |
| Rekomendasikan laptop untuk coding | `recommend_products` |

Evaluasi:
- Tool selection correctness.
- Tool execution success.
- Validity of product IDs.
- Final answer groundedness.
- Number of tool calls.
- Agent latency.

#### Groundedness tests

Periksa:
- Harga sama dengan database.
- RAM sama dengan database.
- GPU tidak dikarang.
- Product ID valid.
- Chatbot mengakui informasi yang tidak tersedia.
- Produk di luar budget tidak ditampilkan sebagai produk yang memenuhi filter.

#### End-to-end tests

1. Buka website.
2. Cari laptop.
3. Buka detail produk.
4. Masuk ke chatbot.
5. Tanyakan rekomendasi.
6. Minta perbandingan.
7. Klik produk rekomendasi.
8. Pastikan detail produk sesuai.

**Expected output:** automated test results dan evaluation report tersedia.

### Step 15. Deployment

**Objective:** deploy frontend, backend, dan database.

Deployment architecture:

```text
GitHub Repository
       |
       +--------------------+
       |                    |
       v                    v
     Vercel               Render
   Static Frontend      FastAPI Backend
       |                    |
       +------ HTTPS API ---+
                            |
                            v
                    Supabase PostgreSQL
                            |
                            v
                        Gemini API
```

#### Frontend deployment — Vercel

1. Push repository ke GitHub.
2. Import repository ke Vercel.
3. Pilih `frontend` sebagai Root Directory.
4. Konfigurasikan static output sesuai struktur file.
5. Tambahkan frontend environment/configuration untuk public API base URL.
6. Deploy.
7. Uji semua halaman dan asset.

Untuk frontend statis tanpa framework, pastikan konfigurasi Vercel sesuai dengan struktur multi-page HTML. Jangan mengasumsikan routing SPA diperlukan.

#### Backend deployment — Render

1. Siapkan Dockerfile atau konfigurasi Python runtime.
2. Buat Web Service.
3. Hubungkan repository.
4. Konfigurasikan Root Directory `backend`.
5. Tentukan build dan start command.
6. Tambahkan environment variables.
7. Deploy.
8. Uji endpoint health dan API docs.

Contoh start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

#### CORS

Izinkan hanya origin yang diperlukan:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "https://your-project.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)
```

Ganti origin sesuai local server dan domain production sebenarnya.

#### Production checklist

- API keys tidak ada di frontend atau repository.
- Backend hanya memakai production credentials.
- CORS dibatasi.
- Database access policy benar.
- Input API divalidasi.
- Rate limiting dasar tersedia.
- Error response tidak membocorkan secrets atau stack traces.
- Provider quota dan biaya dipantau.

**Expected output:** website publik dapat mengakses backend dan chatbot berjalan di production.

### Step 16. Documentation and Portfolio Presentation

**Objective:** menjadikan project mudah dipahami dan dievaluasi recruiter.

README minimal berisi:
- Project overview.
- Features.
- Tech stack.
- System architecture.
- RAG pipeline.
- AI Agent and tools.
- Database design.
- Installation.
- Environment variables.
- API documentation.
- Evaluation results.
- Deployment.
- Limitations.

Dokumentasi tambahan:

```text
docs/
├── PRD.md
├── ARCHITECTURE.md
├── API_DOCUMENTATION.md
├── DATABASE_SCHEMA.md
└── EVALUATION_REPORT.md
```

Buat demo video sekitar 2–3 menit:
1. Homepage.
2. Product catalog.
3. Product detail.
4. AI recommendation.
5. Product comparison.
6. Demonstrasi tool calling.
7. Penjelasan singkat RAG retrieval.

Portfolio description sebaiknya menonjolkan:
- LLM integration.
- Retrieval-Augmented Generation.
- Vector database.
- Semantic and hybrid search.
- AI Agent with tool calling.
- FastAPI backend.
- Vanilla JavaScript frontend.
- Evaluation and deployment.

**Expected output:** README, dokumentasi, evaluation report, demo video, dan public website siap dicantumkan di CV/portfolio.

---

# 14. Development Milestones and Timeline

Estimasi pengerjaan pribadi sekitar 4–6 minggu dengan alokasi 2–4 jam per hari. Ini estimasi perencanaan, bukan deadline wajib.

| Milestone | Steps | Deliverable |
|---|---|---|
| M1 — Foundation | 1–3 | Repository, static frontend, FastAPI |
| M2 — Product & Database | 4–6 | Dataset, Supabase, product API |
| M3 — RAG | 7–9 | Ingestion, embeddings, retrieval |
| M4 — Agent | 10–11 | LLM, tools, agent orchestration |
| M5 — Integration | 12–13 | Chat UI dan shopping website |
| M6 — Release | 14–16 | Testing, deployment, documentation |

Suggested weekly plan:

| Week | Focus |
|---|---|
| 1 | Repository, HTML/CSS/JS foundation, FastAPI |
| 2 | Dataset, Supabase, product API |
| 3 | Ingestion, embeddings, RAG |
| 4 | LLM integration dan AI Agent |
| 5 | Chat integration, frontend completion, testing |
| 6 | Deployment, documentation, portfolio presentation |

---

# 15. Technical Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Embedding model/dimension mismatch | Vector insertion or search fails | Verify model dimension before creating vector column |
| Poor product data quality | Irrelevant recommendations | Validate and normalize dataset |
| RAG retrieves irrelevant documents | Incorrect answer | Build evaluation dataset and tune retrieval |
| LLM hallucinates specifications | Misleading recommendation | Grounded prompts, structured data validation, product ID validation |
| Agent calls wrong tool | Incorrect workflow | Tool schemas, test cases, iteration limit |
| API quota or cost | Chat unavailable or expensive | Rate limit, token limits, monitor usage |
| External image disappears | Broken product cards | Prefer locally stored assets with suitable usage rights |
| Frontend/backend CORS issue | API calls blocked | Configure exact allowed origins |
| Service role key exposed | Database security risk | Keep secret only in backend environment |
| Static multi-page routing issue | Page not found | Test direct URL access and Vercel static configuration |

---

# 16. Recommended Development Principles

1. **Build incrementally.** Jangan membangun seluruh fitur sekaligus.
2. **Test each step.** Lanjut ke step berikutnya setelah output step saat ini berhasil.
3. **Keep frontend simple.** Gunakan HTML, CSS, dan Vanilla JavaScript; jangan menambah framework tanpa kebutuhan nyata.
4. **Separate responsibilities.** Pisahkan API, product logic, RAG, agent, dan UI.
5. **Use structured data for exact constraints.** Harga, RAM, dan spesifikasi numerik diproses backend.
6. **Use RAG for semantic context.** Retrieval membantu menemukan informasi yang relevan berdasarkan makna.
7. **Keep the agent controlled.** Hanya tools yang diizinkan yang dapat dieksekusi.
8. **Evaluate, not just demonstrate.** Siapkan test set dan metrik untuk membuktikan kualitas sistem.
9. **Protect secrets.** API keys hanya berada di backend.
10. **Document limitations.** Jelaskan batasan dataset, model, dan hasil evaluasi secara jujur.

---

# 17. Official Documentation

| Technology | Documentation |
|---|---|
| HTML | https://developer.mozilla.org/en-US/docs/Web/HTML |
| CSS | https://developer.mozilla.org/en-US/docs/Web/CSS |
| JavaScript | https://developer.mozilla.org/en-US/docs/Web/JavaScript |
| Fetch API | https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API |
| FastAPI | https://fastapi.tiangolo.com/ |
| Pydantic | https://docs.pydantic.dev/ |
| Gemini API | https://ai.google.dev/gemini-api/docs |
| Supabase | https://supabase.com/docs |
| pgvector | https://github.com/pgvector/pgvector |
| Vercel | https://vercel.com/docs |
| Render | https://render.com/docs |
| pytest | https://docs.pytest.org/ |

---

# 18. Final Technical Decisions

Baseline technology choices for the project:

| Layer | Selected technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Frontend framework | None |
| Backend language | Python |
| Backend framework | FastAPI |
| Validation | Pydantic |
| LLM | Gemini API (subject to model availability and evaluation) |
| Embedding | Gemini Embedding API (subject to model availability and dimension verification) |
| Agent | Native function/tool calling |
| Database | Supabase PostgreSQL |
| Vector search | pgvector |
| Frontend hosting | Vercel |
| Backend hosting | Render |
| Version control | GitHub |

**Recommended starting point:** Step 1 — Project Initialization & Repository Setup.

Pengerjaan dilakukan secara bertahap. Setiap step akan mencakup:
- Tujuan.
- Struktur folder dan file.
- Kode lengkap yang diperlukan.
- Penjelasan fungsi kode.
- Perintah terminal.
- Cara menjalankan.
- Cara testing.
- Expected output.

Jangan melanjutkan ke step berikutnya sebelum step yang sedang dikerjakan berhasil dan hasilnya sudah diverifikasi.
