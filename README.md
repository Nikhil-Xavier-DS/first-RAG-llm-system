# 🧠⚡ RAG SYSTEM // LOCAL-FIRST // NO CLOUD

> booting knowledge engine...
> loading embeddings...
> indexing your brain...

Build your own **private Retrieval-Augmented Generation (RAG) system**  
No cloud. No leaks. Just your data + local LLM power.

---

## 🔍 WHAT THIS DOES

- 🗂️ Index your personal documents locally  
- 🧠 Semantic + keyword (hybrid) search via OpenSearch  
- 🤖 Plug into LLMs for contextual answers  
- 🔒 100% offline + privacy-first  

---

## ⚙️ STACK

* OpenSearch             // vector + keyword search
* SentenceTransformers   // embeddings
* Local LLMs             // reasoning layer
* Docker                 // infra in a box

---

## 🚀 QUICKSTART


### 1. Install dependencies

```bash
pip install -r requirements.txt
````

---

### 2. Pull base images

```bash
docker pull opensearchproject/opensearch:2.11.0
docker pull opensearchproject/opensearch-dashboards:2.11.0
```

---

### 3. Launch OpenSearch node

```bash
docker run -d --name opensearch \
  -p 9200:9200 -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "DISABLE_SECURITY_PLUGIN=true" \
  opensearchproject/opensearch:2.11.0
```

---

### 4. Launch dashboards

```bash
docker run -d --name opensearch-dashboards \
  -p 5601:5601 \
  --link opensearch:opensearch \
  -e "OPENSEARCH_HOSTS=http://opensearch:9200" \
  -e "DISABLE_SECURITY_DASHBOARDS_PLUGIN=true" \
  opensearchproject/opensearch-dashboards:2.11.0
```

---

### 5. Enable hybrid search pipeline

```bash
curl -XPUT "http://localhost:9200/_search/pipeline/nlp-search-pipeline" \
-H 'Content-Type: application/json' -d'
{
  "description": "Hybrid search post-processing",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean",
          "parameters": {
            "weights": [0.3, 0.7]
          }
        }
      }
    }
  ]
}
'
```

---

### 6. Run the system

```bash
python start.py
```

---

## 🧪 VERIFY

```
OpenSearch API   -> http://localhost:9200
Dashboards UI    -> http://localhost:5601
```

---

## ⚠️ NOTES

* If containers exit with `137` → you're out of RAM
* Increase memory in Docker Desktop or reduce heap
* Security plugins are disabled (dev only)

---

## 🧠 DESIGN PHILOSOPHY

```
your data > their servers
local compute > API bills
control > convenience
```

---

## 🔥 NEXT STEPS

* Add your own documents
* Swap in a stronger local LLM
* Tune hybrid weights (0.3 / 0.7 is a starting point)
* Build a UI (Streamlit / CLI / API)

---

## 🏁 END

```
> system ready
> ask your data anything
```