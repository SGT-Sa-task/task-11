# -*- coding: utf-8 -*-
from odoo import _, fields, models


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    x_social_platform = fields.Selection(
        selection=[
            ('facebook', 'Facebook'),
            ('tiktok', 'TikTok'),
            ('other', 'Other'),
        ],
        string='Social Platform',
        index=True,
        help='Social media platform source (e.g. Facebook, TikTok, Other)',
    )
    x_social_profile_name = fields.Char(
        string='Social Profile Name',
        help='Name or username of the customer on the social platform',
    )
    x_social_profile_url = fields.Char(
        string='Social Profile URL',
        help='Direct URL to the customer social media profile',
    )
    x_social_post_url = fields.Char(
        string='Social Post URL',
        help='Direct URL to the source post, video, or comment',
    )
    x_social_page_url = fields.Char(
        string='Social Page URL',
        help='Direct URL to the source Fanpage, group, or channel',
    )
    x_social_post_text = fields.Text(
        string='Social Post Content',
        help='Original text or comment content from the social interaction',
    )
