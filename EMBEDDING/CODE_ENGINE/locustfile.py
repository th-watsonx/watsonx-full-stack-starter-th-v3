from locust import HttpUser, task, between

class ChatUser(HttpUser):
    wait_time = between(0.1, 0.2)

    @task
    def send_embedding_request(self):
        payload = {
            "sentence": ["This is a test sentence."]
        }
        self.client.post("/sentence_embedding_v1", json=payload)
# locust -f locust.py --host=https://embedding-watsonx-full-stack.1tirquafhxvz.us-south.codeengine.appdomain.cloud