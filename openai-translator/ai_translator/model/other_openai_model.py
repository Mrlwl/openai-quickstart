import requests
import simplejson
import time
import os
import openai

from model import Model
from utils import LOG
from openai import OpenAI

# 阿里云百炼大模型
class OtherOpenAIModel(Model):
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=base_url)

    def make_request(self, prompt):
        attempts = 0
        while attempts < 3:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                translation = response.choices[0].message.content.strip()

                return translation, True
            except openai.RateLimitError as e:
                attempts += 1
                if attempts < 3:
                    LOG.warning("Rate limit reached. Waiting for 60 seconds before retrying.")
                    time.sleep(60)
                else:
                    raise Exception("Rate limit reached. Maximum attempts exceeded.")
            except openai.APIConnectionError as e:
                print("The server could not be reached")
                print(e.__cause__)  # an underlying Exception, likely raised within httpx.            except requests.exceptions.Timeout as e:
                raise Exception(f"api接口连接错误：{e}")
            except openai.APIStatusError as e:
                print("Another non-200-range status code was received")
                print(e.status_code)
                print(e.response)
                raise Exception(f"api接口调用错误：{e}")
            except Exception as e:
                raise Exception(f"发生了未知错误：{e}")
        return "", False
