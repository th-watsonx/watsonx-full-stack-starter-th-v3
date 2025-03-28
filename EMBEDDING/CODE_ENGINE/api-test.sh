# Basic test with a single sentence
curl -X POST https://embedding-watsonx-full-stack.1tirquafhxvz.us-south.codeengine.appdomain.cloud/sentence_embedding_v1 \
  -H "Content-Type: application/json" \
  -d '{"sentence": ["This is a test sentence."]}'

# Test with multiple sentences
curl -X POST http://localhost:8080/sentence_embedding_v1 \
  -H "Content-Type: application/json" \
  -d '{"sentence": ["This is the first sentence.", "Here is another one.", "And a third example."]}' 

# Test with a longer text that might require more processing time
curl -X POST http://localhost:8080/sentence_embedding_v1 \
  -H "Content-Type: application/json" \
  -d '{"sentence": ["This is a much longer piece of text that the model will need to process. It contains multiple sentences and should generate a meaningful embedding that captures the semantic content of the entire passage. The embedding model will analyze this text and convert it into a high-dimensional vector representation."]}'

# Test multiple requests in parallel (Linux/Mac)
for i in {1..5}; do
  curl -X POST http://localhost:8080/sentence_embedding_v1 \
    -H "Content-Type: application/json" \
    -d '{"sentence": ["Parallel request number '"$i"'"]}' &
done