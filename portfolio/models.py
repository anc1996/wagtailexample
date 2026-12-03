

from wagtail.models import Page
from wagtail.fields import StreamField
from wagtail.admin.panels import FieldPanel

from portfolio.blocks import PortfolioStreamBlock

# Create your models here.
class PortfolioPage(Page):
	# parent_page_types限制此类型可以在哪些页面类型下创建
	# 它是一个列表，包含一个或多个字符串，每个字符串表示一个 Wagtail 页面模型的完整路径。
	parent_page_types = ["home.HomePage"]  # 限定在主页下创建
	
	body = StreamField(
		PortfolioStreamBlock(),
		blank=True,
		use_json_field=True,
		help_text="使用此部分列出您的项目和技能.",
	)  # 个人作品集页面的正文内容
	
	content_panels = Page.content_panels + [
		FieldPanel("body"),
	]