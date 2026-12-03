#!/user/bin/env python3
# -*- coding: utf-8 -*-

from django.db import models
from modelcluster.fields import ParentalKey
from wagtail.admin.panels import (
	FieldPanel,
	MultiFieldPanel, PublishingPanel, InlinePanel, FieldRowPanel,
)
from wagtail.contrib.forms.models import AbstractFormField, AbstractEmailForm
from wagtail.contrib.forms.panels import FormSubmissionsPanel
from wagtail.contrib.settings.models import (
    BaseGenericSetting,
    register_setting,
)
from wagtail.fields import RichTextField
from wagtail.models import DraftStateMixin, RevisionMixin, PreviewableMixin, TranslatableMixin
from wagtail.snippets.models import register_snippet


# register_snippet：用于注册一个片段 (snippet) 模型，使其可以在 Wagtail 后台的片段管理器中进行管理。
@register_setting
class NavigationSettings(BaseGenericSetting):
	"""导航设置"""
	# BaseGenericSetting 基础模型类来定义适用于所有网页（而不仅仅是一个页面）的设置模型。
	
	linkedin_url = models.URLField(verbose_name="LinkedIn URL", blank=True) # linkedIn 链接
	github_url = models.URLField(verbose_name="GitHub URL", blank=True) # github 链接
	mastodon_url = models.URLField(verbose_name="Mastodon URL", blank=True) # Mastodon 链接
	
	panels = [
	    MultiFieldPanel(
	        [
	            FieldPanel("linkedin_url"),
	            FieldPanel("github_url"),
	            FieldPanel("mastodon_url"),
	        ],
	        "Social settings", # 社交设置
	    )
	]
	

@register_snippet
class FooterText(
    DraftStateMixin, # DraftStateMixin 允许你在 Wagtail 中使用草稿状态。
    RevisionMixin, # RevisionMixin 允许你在 Wagtail 中使用版本控制。
    PreviewableMixin, # PreviewableMixin 允许你在 Wagtail 中使用预览功能。
    TranslatableMixin, # TranslatableMixin 允许你在 Wagtail 中使用多语言功能。
    models.Model, # models.Model 是 Django 的基础模型类，所有模型都应该继承自它。
):

    body = RichTextField() # 页脚文本

    panels = [
        FieldPanel("body"), # 页脚文本字段
        PublishingPanel(), # 发布面板
    ]

    def __str__(self):
        return "Footer text" # 页脚文本的字符串表示
	
	# get_preview_template：确定渲染预览的模板。
    def get_preview_template(self, request, mode_name):
        return "base.html"

	# get_preview_context：获取预览上下文。
    def get_preview_context(self, request, mode_name):
        return {"footer_text": self.body}

	# Meta 类保存有关模型的元数据。它继承自 TranslatableMixin.Meta 类，并将 verbose_name_plural 属性设置为 “Footer Text” 。
    class Meta(TranslatableMixin.Meta):
        verbose_name_plural = "Footer Text"
        

"""FormField、FormPage设置联系页面将帮助您与对您的技能感兴趣的潜在客户、雇主或其他专业人士建立联系。"""

class FormField(AbstractFormField):

	"""表单字段"""
	
	# 定义 FormField 和 FormPage 模型之间的父子关系。一个 FormPage 可以有多个 FormField，但是一个 FormField 只能属于一个 FormPage。
	page = ParentalKey('FormPage', on_delete=models.CASCADE, related_name='form_fields')
	# related_name:通过 form_page_instance.form_fields.all() 来获取与特定 FormPage 实例关联的所有 FormField 实例。

class FormPage(AbstractEmailForm):
	"""联系页面"""
	#  AbstractEmailForm 提供表单到电子邮件功能。
	# 继承， from_address（发件人地址）、to_address（收件人地址）和 subject（邮件主题）字段 。
	
	# 介绍文本
	intro = RichTextField(blank=True)
	# 感谢文本
	thank_you_text = RichTextField(blank=True)
	
	"""
		FieldPanel 用于在 Wagtail 管理后台的编辑界面中显示单个模型字段（field）。它是最基本的面板类型，用于呈现模型中的单个属性（例如 CharField, TextField, IntegerField 等）
		MultiFieldPanel 用于将多个字段组合在一起，并在 Wagtail 管理后台的编辑界面中作为一个逻辑分组显示。它可以在视觉上将相关的字段组织在一起，提高编辑界面的可读性和易用性。
		InlinePanel 用于在 Wagtail 管理后台的编辑界面中显示与父模型相关联的子模型（例如 ForeignKey 或 OneToOneField）。它允许你在同一页面上编辑父模型和子模型的实例。
		FieldRowPanel 用于将多个字段水平排列在同一行中。 这对于并排放置相关的字段非常有用，可以节省屏幕空间并提高编辑效率。
	"""
	content_panels = AbstractEmailForm.content_panels + [
	    FormSubmissionsPanel(),
	    FieldPanel('intro'),# 通过 FieldPanel 来定义表单的介绍文本。FieldPanel 允许你在 Wagtail 后台中直接编辑与 FormPage 相关的字段。
	    InlinePanel('form_fields', label="Form fields"),# 通过 InlinePanel 来定义与 FormPage 相关的表单字段。InlinePanel 允许你在同一页面上编辑与父模型相关联的子模型实例。
	    FieldPanel('thank_you_text'), # 通过 FieldPanel 来定义表单提交后的感谢文本。
	    MultiFieldPanel([
	        FieldRowPanel([
	            FieldPanel('from_address'), # 发件人地址
	            FieldPanel('to_address'), # 收件人地址
	        ]),
	        FieldPanel('subject'), # 邮件主题
	    ], "Email"),
	]