# -*- coding: utf-8 -*-
import json
import logging
from urllib.parse import urlparse

from odoo import _, http
from odoo.http import request
from werkzeug.wrappers import Response

_logger = logging.getLogger(__name__)

ALLOWED_PLATFORMS = {'facebook', 'tiktok', 'other'}
VALID_URL_SCHEMES = {'http', 'https'}


class SocialDealController(http.Controller):
    """REST API Controller for handling Social CRM Deal creation."""

    def _get_cors_headers(self, origin=None):
        """Compute CORS headers if origin is present in allowed origins config parameter."""
        if not origin:
            return {}
        param_value = request.env['ir.config_parameter'].sudo().get_param(
            'social_crm_deal.allowed_origins', ''
        )
        allowed_origins = [o.strip() for o in param_value.split(',') if o.strip()]
        if origin in allowed_origins:
            return {
                'Access-Control-Allow-Origin': origin,
                'Access-Control-Allow-Methods': 'POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type, X-API-Key',
                'Access-Control-Max-Age': '86400',
            }
        return {}

    def _json_response(self, data, status=200, headers=None):
        """Construct Werkzeug Response with UTF-8 JSON payload and CORS headers."""
        response_headers = {
            'Content-Type': 'application/json; charset=utf-8',
        }
        if headers:
            response_headers.update(headers)
        return Response(
            json.dumps(data, ensure_ascii=False),
            status=status,
            mimetype='application/json',
            headers=response_headers,
        )

    def _is_valid_url(self, url):
        """Validate if url has valid HTTP or HTTPS scheme and a non-empty domain."""
        if not url or not isinstance(url, str):
            return False
        try:
            parsed = urlparse(url.strip())
            return parsed.scheme in VALID_URL_SCHEMES and bool(parsed.netloc)
        except Exception:
            return False

    @http.route(
        '/social_deal/create',
        type='http',
        auth='public',
        methods=['POST', 'OPTIONS'],
        csrf=False,
    )
    def create_social_deal(self, **kwargs):
        """Handle preflight OPTIONS request and POST request to create CRM Lead."""
        origin = request.httprequest.headers.get('Origin')
        cors_headers = self._get_cors_headers(origin)

        # 1. Handle OPTIONS preflight request
        if request.httprequest.method == 'OPTIONS':
            if not cors_headers:
                # Origin is either missing or not whitelisted
                return Response('', status=403)
            return Response('', status=204, headers=cors_headers)

        # 2. Authenticate API Key
        api_key = request.httprequest.headers.get('X-API-Key')
        configured_api_key = request.env['ir.config_parameter'].sudo().get_param(
            'social_crm_deal.api_key', ''
        )
        if (
            not api_key
            or not configured_api_key
            or api_key.strip() != configured_api_key.strip()
        ):
            return self._json_response(
                {
                    'status': 'error',
                    'message': str(_('Unauthorized: Invalid or missing API Key')),
                },
                status=401,
                headers=cors_headers,
            )

        # 3. Parse and validate JSON payload
        raw_body = request.httprequest.data
        if not raw_body or not raw_body.strip():
            return self._json_response(
                {
                    'status': 'error',
                    'message': str(_('Bad Request: Empty request body')),
                },
                status=400,
                headers=cors_headers,
            )

        try:
            payload = json.loads(raw_body.decode('utf-8'))
        except (ValueError, UnicodeDecodeError) as e:
            return self._json_response(
                {
                    'status': 'error',
                    'message': str(_('Bad Request: Invalid JSON payload - %(error)s', error=str(e))),
                },
                status=400,
                headers=cors_headers,
            )

        if not isinstance(payload, dict) or not payload:
            return self._json_response(
                {
                    'status': 'error',
                    'message': str(_('Bad Request: Payload must be a non-empty JSON object')),
                },
                status=400,
                headers=cors_headers,
            )

        # Validate platform if provided
        raw_platform = payload.get('x_social_platform')
        platform = None
        if raw_platform:
            if (
                not isinstance(raw_platform, str)
                or raw_platform.strip().lower() not in ALLOWED_PLATFORMS
            ):
                return self._json_response(
                    {
                        'status': 'error',
                        'message': str(_(
                            "Bad Request: Invalid 'x_social_platform' value '%(platform)s'. Allowed: %(allowed)s",
                            platform=str(raw_platform),
                            allowed=', '.join(sorted(ALLOWED_PLATFORMS)),
                        )),
                    },
                    status=400,
                    headers=cors_headers,
                )
            platform = raw_platform.strip().lower()

        # Validate URLs if provided
        url_fields = ['x_social_profile_url', 'x_social_post_url', 'x_social_page_url']
        for url_field in url_fields:
            url_val = payload.get(url_field)
            if url_val is not None:
                if not isinstance(url_val, str) or (url_val.strip() and not self._is_valid_url(url_val)):
                    return self._json_response(
                        {
                            'status': 'error',
                            'message': str(_(
                                "Bad Request: Invalid URL format for field '%(field)s'",
                                field=url_field,
                            )),
                        },
                        status=400,
                        headers=cors_headers,
                    )

        # Determine Lead Name (default if absent)
        lead_name = (payload.get('name') or '').strip()
        profile_name = (payload.get('x_social_profile_name') or '').strip()

        if not lead_name:
            if profile_name and platform:
                lead_name = f"Social Deal - {profile_name} ({platform})"
            elif profile_name:
                lead_name = f"Social Deal - {profile_name}"
            elif platform:
                lead_name = f"Social Deal - {platform}"
            elif payload.get('contact_name'):
                lead_name = f"Social Deal - {str(payload.get('contact_name')).strip()}"
            else:
                return self._json_response(
                    {
                        'status': 'error',
                        'message': str(_(
                            "Bad Request: Missing required data to identify deal. "
                            "Provide at least 'name', 'x_social_profile_name', or 'contact_name'."
                        )),
                    },
                    status=400,
                    headers=cors_headers,
                )

        # Build values dictionary for crm.lead
        vals = {
            'name': lead_name,
        }
        if platform:
            vals['x_social_platform'] = platform
        if profile_name:
            vals['x_social_profile_name'] = profile_name

        for field in url_fields:
            val = payload.get(field)
            if val and isinstance(val, str) and val.strip():
                vals[field] = val.strip()

        if payload.get('x_social_post_text'):
            vals['x_social_post_text'] = str(payload['x_social_post_text'])

        for std_field in ['contact_name', 'email_from', 'phone']:
            val = payload.get(std_field)
            if val and isinstance(val, str) and val.strip():
                vals[std_field] = val.strip()

        # 4. Create CRM Lead record
        try:
            lead = request.env['crm.lead'].sudo().create(vals)
            return self._json_response(
                {
                    'status': 'success',
                    'message': str(_('CRM Deal created successfully')),
                    'data': {
                        'lead_id': lead.id,
                        'name': lead.name,
                    },
                },
                status=201,
                headers=cors_headers,
            )
        except Exception:
            _logger.exception("Failed to create social CRM deal with values: %s", vals)
            return self._json_response(
                {
                    'status': 'error',
                    'message': str(_('Internal Server Error: Failed to create deal')),
                },
                status=500,
                headers=cors_headers,
            )
