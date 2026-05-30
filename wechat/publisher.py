import time
import requests
from config import Config


class WeChatPublisher:
    BASE_URL = "https://api.weixin.qq.com/cgi-bin"

    def __init__(self):
        self._access_token = None
        self._token_expires_at = 0

    def _get_access_token(self) -> str:
        if self._access_token and time.time() < self._token_expires_at:
            return self._access_token
        url = f"{self.BASE_URL}/token"
        params = {
            "grant_type": "client_credential",
            "appid": Config.WECHAT_APPID,
            "secret": Config.WECHAT_APPSECRET,
        }
        resp = requests.get(url, params=params, timeout=10).json()
        if "access_token" not in resp:
            raise Exception(f"获取 access_token 失败：{resp}")
        self._access_token = resp["access_token"]
        self._token_expires_at = time.time() + resp.get("expires_in", 7200) - 300
        return self._access_token

    def upload_thumb_media(self, image_path: str) -> str:
        token = self._get_access_token()
        url = f"{self.BASE_URL}/material/add_material?access_token={token}&type=image"
        with open(image_path, "rb") as f:
            resp = requests.post(url, files={"media": f}, timeout=30).json()
        if "media_id" not in resp:
            raise Exception(f"上传封面图失败：{resp}")
        return resp["media_id"]

    def create_draft(self, title: str, content: str, thumb_media_id: str = "") -> str:
        token = self._get_access_token()
        url = f"{self.BASE_URL}/draft/add?access_token={token}"

        article = {
            "title": title,
            "content": content,
            "content_source_url": "",
            "need_open_comment": 0,
            "only_fans_can_comment": 0,
        }
        if thumb_media_id:
            article["thumb_media_id"] = thumb_media_id

        data = {"articles": [article]}
        resp = requests.post(url, json=data, timeout=30).json()
        if "media_id" not in resp:
            raise Exception(f"创建草稿失败：{resp}")
        return resp["media_id"]

    def publish_draft(self, media_id: str) -> str:
        token = self._get_access_token()
        url = f"{self.BASE_URL}/freepublish/submit?access_token={token}"
        data = {"media_id": media_id}
        resp = requests.post(url, json=data, timeout=30).json()
        if resp.get("errcode", 0) != 0:
            raise Exception(f"发布失败：{resp}")
        return resp.get("publish_id", "")

    def publish_article(self, title: str, html_content: str, thumb_media_id: str = "") -> str:
        draft_id = self.create_draft(title, html_content, thumb_media_id)
        publish_id = self.publish_draft(draft_id)
        return publish_id
