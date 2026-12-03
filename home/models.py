from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel

from wagtail.models import Page
from wagtail.fields import RichTextField

class HomePage(Page):
    
    # hero_text 和 hero_cta 是 CharField ，即用于存储短文本的 Django 字符串字段。
    
    #  Hero 部分
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="首页图片",
    ) # 主页的图片
    
    hero_text = models.CharField(
        blank=True,
        max_length=255, help_text="为网站撰写简介"
    ) # 主页的标题文本
    
    hero_cta = models.CharField(
        blank=True,
        verbose_name="Hero CTA",
        max_length=255,
        help_text="个人魅力",
    ) # 主页的 CTA 文本
    
    hero_cta_link = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="主召 CTA 链接",
        help_text="选择要链接到个人魅力的页面",
    )
    
    # body 是一个 RichTextField，一种特殊的 Wagtail 字段。blank=True 表示这个字段不是必须的，可以留空。你可以使用任何 Django 的核心字段。
    body = RichTextField(blank=True) # 主页的正文内容

    # content_panels 定义了编辑界面的功能和布局。将字段添加到 content_panels 让你可以在 Wagtail 后台编辑它们。
    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("image"),
                FieldPanel("hero_text"),
                FieldPanel("hero_cta"),
                FieldPanel("hero_cta_link"),
            ],
            heading="Hero 部分",
        ),
        FieldPanel('body'),
    ]
