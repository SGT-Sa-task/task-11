# -*- coding: utf-8 -*-
import json
import sys
from unittest.mock import MagicMock, patch

from odoo.tests.common import TransactionCase
from ..controllers.social_deal_controller import SocialDealController


class TestSocialDeal(TransactionCase):
    """Test suite for Social CRM Deal module.

    Covers:
    - TC01: Model fields creation, read, write
    - TC02: Happy path deal creation via controller logic (Facebook & TikTok fallback name)
    - TC03: Missing and invalid API Key authentication (401)
    - TC04: Invalid payload and validation errors (400)
    - TC05: CORS headers verification for allowed vs disallowed origins (OPTIONS & POST)
    - TC06: Vietnamese diacritics and emoji encoding handling
    """

    def setUp(self):
        super(TestSocialDeal, self).setUp()
        self.api_key = 'demo_secret_key_123456'
        self.allowed_origins = 'https://www.facebook.com,https://www.tiktok.com,http://localhost:3000'

        # Configure test system parameters
        self.env['ir.config_parameter'].sudo().set_param(
            'social_crm_deal.api_key', self.api_key
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'social_crm_deal.allowed_origins', self.allowed_origins
        )

        self.controller = SocialDealController()
        self.controller_module = sys.modules[SocialDealController.__module__]

    def _call_controller(self, method='POST', headers=None, data=None):
        """Simulate an HTTP request against SocialDealController with mocked request."""
        mock_request = MagicMock()
        mock_request.env = self.env
        mock_request.httprequest.method = method

        req_headers = headers.copy() if headers else {}
        mock_request.httprequest.headers.get = lambda k, default=None: req_headers.get(k, default)

        if data is not None:
            if isinstance(data, (dict, list)):
                mock_request.httprequest.data = json.dumps(data, ensure_ascii=False).encode('utf-8')
            elif isinstance(data, str):
                mock_request.httprequest.data = data.encode('utf-8')
            elif isinstance(data, bytes):
                mock_request.httprequest.data = data
        else:
            mock_request.httprequest.data = b''

        with patch.object(self.controller_module, 'request', mock_request):
            return self.controller.create_social_deal()

    def test_tc01_model_fields_crud(self):
        """TC01: Verify crm.lead model custom fields creation, persistence, and update."""
        lead = self.env['crm.lead'].create({
            'name': 'Test Social Lead TC01',
            'contact_name': 'Nguyen Van A',
            'email_from': 'nguyenvana@example.com',
            'phone': '0901234567',
            'x_social_platform': 'facebook',
            'x_social_profile_name': 'Nguyen Van A',
            'x_social_profile_url': 'https://facebook.com/nguyenvana',
            'x_social_post_url': 'https://facebook.com/post/101',
            'x_social_page_url': 'https://facebook.com/fanpage',
            'x_social_post_text': 'Nội dung bài viết mẫu từ Facebook',
        })

        self.assertTrue(lead.id, "Lead should be created successfully")
        self.assertEqual(lead.x_social_platform, 'facebook')
        self.assertEqual(lead.x_social_profile_name, 'Nguyen Van A')
        self.assertEqual(lead.x_social_profile_url, 'https://facebook.com/nguyenvana')
        self.assertEqual(lead.x_social_post_url, 'https://facebook.com/post/101')
        self.assertEqual(lead.x_social_page_url, 'https://facebook.com/fanpage')
        self.assertEqual(lead.x_social_post_text, 'Nội dung bài viết mẫu từ Facebook')

        # Test updating fields
        lead.write({
            'x_social_platform': 'tiktok',
            'x_social_profile_name': 'nguyenvana_tiktok',
        })
        self.assertEqual(lead.x_social_platform, 'tiktok')
        self.assertEqual(lead.x_social_profile_name, 'nguyenvana_tiktok')

    def test_tc02_happy_path_creation_controller(self):
        """TC02: Happy path creation through controller logic (Facebook & TikTok fallback name)."""
        # 1. Full payload with explicit deal name
        payload = {
            'name': 'Tư vấn giải pháp CRM Doanh nghiệp - Facebook',
            'contact_name': 'Trần Văn Bình',
            'email_from': 'binhtv@example.com',
            'phone': '0912345678',
            'x_social_platform': 'facebook',
            'x_social_profile_name': 'Tran Van Binh',
            'x_social_profile_url': 'https://facebook.com/tranvanbinh',
            'x_social_post_url': 'https://facebook.com/saigontrade/posts/555',
            'x_social_page_url': 'https://facebook.com/saigontrade',
            'x_social_post_text': 'Tôi muốn nhận báo giá dịch vụ CRM.',
        }
        headers = {
            'X-API-Key': self.api_key,
            'Origin': 'https://www.facebook.com',
            'Content-Type': 'application/json',
        }

        response = self._call_controller(method='POST', headers=headers, data=payload)
        self.assertEqual(response.status_code, 201, "Expected HTTP 201 Created")

        body = json.loads(response.get_data(as_text=True))
        self.assertEqual(body.get('status'), 'success')
        self.assertEqual(body.get('message'), 'CRM Deal created successfully')
        self.assertIn('lead_id', body.get('data', {}))

        lead_id = body['data']['lead_id']
        lead = self.env['crm.lead'].browse(lead_id)
        self.assertTrue(lead.exists(), "Created lead must exist in the database")
        self.assertEqual(lead.name, 'Tư vấn giải pháp CRM Doanh nghiệp - Facebook')
        self.assertEqual(lead.contact_name, 'Trần Văn Bình')
        self.assertEqual(lead.x_social_platform, 'facebook')
        self.assertEqual(lead.x_social_profile_name, 'Tran Van Binh')
        self.assertEqual(lead.x_social_post_text, 'Tôi muốn nhận báo giá dịch vụ CRM.')

        # 2. Payload without 'name': test auto fallback name generation
        payload_no_name = {
            'contact_name': 'Lê Thị Cúc',
            'x_social_platform': 'tiktok',
            'x_social_profile_name': 'cucle_tiktok',
            'x_social_profile_url': 'https://tiktok.com/@cucle_tiktok',
            'x_social_post_text': 'Cho mình xin thông tin nhé!',
        }
        response_no_name = self._call_controller(method='POST', headers=headers, data=payload_no_name)
        self.assertEqual(response_no_name.status_code, 201)

        body_no_name = json.loads(response_no_name.get_data(as_text=True))
        created_name = body_no_name['data']['name']
        self.assertEqual(created_name, 'Social Deal - cucle_tiktok (tiktok)')

    def test_tc03_missing_and_invalid_api_key(self):
        """TC03: Request with missing or invalid API Key returns HTTP 401 Unauthorized."""
        payload = {
            'name': 'Unauthorized Deal Test',
            'x_social_platform': 'facebook',
            'x_social_profile_name': 'Hacker',
        }

        # 1. Missing X-API-Key
        headers_missing = {
            'Origin': 'https://www.facebook.com',
            'Content-Type': 'application/json',
        }
        res_missing = self._call_controller(method='POST', headers=headers_missing, data=payload)
        self.assertEqual(res_missing.status_code, 401)
        body_missing = json.loads(res_missing.get_data(as_text=True))
        self.assertEqual(body_missing.get('status'), 'error')
        self.assertIn('Unauthorized', body_missing.get('message', ''))

        # 2. Invalid X-API-Key
        headers_invalid = {
            'X-API-Key': 'wrong_api_key_abc_xyz',
            'Origin': 'https://www.facebook.com',
            'Content-Type': 'application/json',
        }
        res_invalid = self._call_controller(method='POST', headers=headers_invalid, data=payload)
        self.assertEqual(res_invalid.status_code, 401)
        body_invalid = json.loads(res_invalid.get_data(as_text=True))
        self.assertEqual(body_invalid.get('status'), 'error')

        # Verify no lead was created with name 'Unauthorized Deal Test'
        leads = self.env['crm.lead'].search([('name', '=', 'Unauthorized Deal Test')])
        self.assertFalse(leads, "No lead should be created when authentication fails")

    def test_tc04_invalid_payload_and_validation(self):
        """TC04: Invalid payload, syntax errors, or invalid data returns HTTP 400 Bad Request."""
        headers = {
            'X-API-Key': self.api_key,
            'Content-Type': 'application/json',
        }

        # 1. Empty body
        res_empty = self._call_controller(method='POST', headers=headers, data="")
        self.assertEqual(res_empty.status_code, 400)
        self.assertEqual(json.loads(res_empty.get_data(as_text=True))['status'], 'error')

        # 2. Malformed JSON syntax
        res_malformed = self._call_controller(method='POST', headers=headers, data="{'invalid': json,}")
        self.assertEqual(res_malformed.status_code, 400)

        # 3. Payload is a list instead of a dict
        res_list = self._call_controller(method='POST', headers=headers, data=[1, 2, 3])
        self.assertEqual(res_list.status_code, 400)

        # 4. Invalid platform value (not facebook, tiktok, or other)
        res_bad_platform = self._call_controller(method='POST', headers=headers, data={
            'name': 'Bad Platform Deal',
            'x_social_platform': 'instagram',
        })
        self.assertEqual(res_bad_platform.status_code, 400)
        self.assertIn('x_social_platform', json.loads(res_bad_platform.get_data(as_text=True))['message'])

        # 5. Invalid URL format
        res_bad_url = self._call_controller(method='POST', headers=headers, data={
            'name': 'Bad URL Deal',
            'x_social_platform': 'facebook',
            'x_social_post_url': 'invalid-url-without-scheme',
        })
        self.assertEqual(res_bad_url.status_code, 400)
        self.assertIn('x_social_post_url', json.loads(res_bad_url.get_data(as_text=True))['message'])

        # 6. Missing all identifiers (no name, no profile name, no contact name)
        res_no_id = self._call_controller(method='POST', headers=headers, data={
            'x_social_platform': 'facebook',
        })
        self.assertEqual(res_no_id.status_code, 400)
        self.assertIn('Missing required data', json.loads(res_no_id.get_data(as_text=True))['message'])

    def test_tc05_cors_headers_allowed_vs_disallowed(self):
        """TC05: Verification of CORS headers for allowed vs disallowed origins in OPTIONS and POST."""
        # 1. OPTIONS Preflight with allowed origin
        allowed_origin = 'http://localhost:3000'
        headers_preflight_allowed = {
            'Origin': allowed_origin,
            'Access-Control-Request-Method': 'POST',
        }
        res_preflight = self._call_controller(method='OPTIONS', headers=headers_preflight_allowed)
        self.assertEqual(res_preflight.status_code, 204, "Allowed origin preflight should return 204")
        self.assertEqual(res_preflight.headers.get('Access-Control-Allow-Origin'), allowed_origin)
        self.assertIn('POST', res_preflight.headers.get('Access-Control-Allow-Methods', ''))
        self.assertIn('X-API-Key', res_preflight.headers.get('Access-Control-Allow-Headers', ''))

        # 2. OPTIONS Preflight with disallowed origin
        disallowed_origin = 'https://unauthorized-site.com'
        headers_preflight_disallowed = {
            'Origin': disallowed_origin,
            'Access-Control-Request-Method': 'POST',
        }
        res_preflight_disallowed = self._call_controller(method='OPTIONS', headers=headers_preflight_disallowed)
        self.assertEqual(res_preflight_disallowed.status_code, 403, "Disallowed origin preflight should return 403")
        self.assertIsNone(res_preflight_disallowed.headers.get('Access-Control-Allow-Origin'))

        # 3. POST with allowed origin includes CORS header
        post_headers_allowed = {
            'X-API-Key': self.api_key,
            'Origin': 'https://www.facebook.com',
            'Content-Type': 'application/json',
        }
        res_post_allowed = self._call_controller(method='POST', headers=post_headers_allowed, data={
            'name': 'CORS Test Allowed Deal',
            'x_social_platform': 'facebook',
        })
        self.assertEqual(res_post_allowed.status_code, 201)
        self.assertEqual(res_post_allowed.headers.get('Access-Control-Allow-Origin'), 'https://www.facebook.com')

        # 4. POST with disallowed origin omits CORS header
        post_headers_disallowed = {
            'X-API-Key': self.api_key,
            'Origin': 'https://evil-hacker.com',
            'Content-Type': 'application/json',
        }
        res_post_disallowed = self._call_controller(method='POST', headers=post_headers_disallowed, data={
            'name': 'CORS Test Disallowed Deal',
            'x_social_platform': 'facebook',
        })
        self.assertEqual(res_post_disallowed.status_code, 201)
        self.assertIsNone(
            res_post_disallowed.headers.get('Access-Control-Allow-Origin'),
            "Disallowed origin must not receive Access-Control-Allow-Origin header",
        )

    def test_tc06_vietnamese_diacritics_and_emojis(self):
        """TC06: Handling of Vietnamese diacritics and emojis in post text and names."""
        vietnamese_text = (
            "Chào công ty SaigonTrade! 👋 Em quan tâm giải pháp CRM Odoo 19 cho chuỗi bán lẻ. "
            "Bên mình có hỗ trợ tích hợp Zalo, Facebook, TikTok và Shopee không ạ? 🛒📦 "
            "Giá trọn gói khoảng bao nhiêu và thời gian bàn giao là mấy tuần? "
            "Cảm ơn công ty rất nhiều! ❤️🔥✨"
        )
        vietnamese_name = "Khách Hàng Tiềm Năng - Nguyễn Quốc Đạt 🌟"
        vietnamese_profile = "Nguyễn Quốc Đạt (Đạt Còi) 🚀"

        payload = {
            'name': vietnamese_name,
            'contact_name': 'Nguyễn Quốc Đạt',
            'email_from': 'quocdat@domain.vn',
            'phone': '0938112233',
            'x_social_platform': 'tiktok',
            'x_social_profile_name': vietnamese_profile,
            'x_social_profile_url': 'https://tiktok.com/@datcoi_official',
            'x_social_post_url': 'https://tiktok.com/@saigontrade/video/88889999',
            'x_social_page_url': 'https://tiktok.com/@saigontrade',
            'x_social_post_text': vietnamese_text,
        }
        headers = {
            'X-API-Key': self.api_key,
            'Origin': 'https://www.tiktok.com',
            'Content-Type': 'application/json',
        }

        response = self._call_controller(method='POST', headers=headers, data=payload)
        self.assertEqual(response.status_code, 201)

        body = json.loads(response.get_data(as_text=True))
        lead_id = body['data']['lead_id']
        lead = self.env['crm.lead'].browse(lead_id)

        # Assert data integrity in database
        self.assertEqual(lead.name, vietnamese_name)
        self.assertEqual(lead.contact_name, 'Nguyễn Quốc Đạt')
        self.assertEqual(lead.x_social_profile_name, vietnamese_profile)
        self.assertEqual(lead.x_social_post_text, vietnamese_text)
