# -*- coding: utf-8 -*-
{
    'name': 'Social CRM Deal',
    'version': '19.0.1.0.0',
    'category': 'Sales/CRM',
    'summary': 'Capture social media leads and deals from Facebook and TikTok via REST API',
    'sequence': 10,
    'description': """
Social CRM Deal Integration
============================
Integrates external social media leads and deals (Facebook, TikTok, etc.) into Odoo CRM.

Key Features:
-------------
* Adds custom social media fields to crm.lead (platform, profile, post URL, page URL, post text).
* Extends CRM Lead/Opportunity form view with a dedicated "Social Info" tab.
* Extends CRM search view to filter and group by social platform.
* Preconfigures default System Parameters for secure API key authentication and CORS whitelist.
* Exposes REST API endpoint `/social_deal/create` for seamless external integration.
    """,
    'author': 'SaigonTrade',
    'website': 'https://saigontrade.vn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'crm',
    ],
    'data': [
        'data/ir_config_parameter_data.xml',
        'views/crm_lead_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
