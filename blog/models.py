from django.db import models
from django import forms
from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.fields import ParentalKey, ParentalManyToManyField
from taggit.models import TaggedItemBase
from wagtail.admin.panels import MultiFieldPanel, FieldPanel

# Add these:
from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.search import index
from wagtail.snippets.models import register_snippet


class BlogIndexPage(Page):
	
	"""博客索引页面模型"""
	
	# 主页的简介内容
	intro = RichTextField(blank=True)  # 简介字段，允许为空
	# 主页的内容面板
	# Page.content_panels 是 Wagtail 提供的一个属性，表示页面的内容面板。
	# 通过将 "intro" 添加到 Page.content_panels 中，我们可以在 Wagtail 后台编辑这个字段。
	content_panels = Page.content_panels + ["intro"]
	
	def get_context(self, request):
		# 更新上下文以仅包含已发布的文章，按 reverse-chron 排序
		context = super().get_context(request) # 调用父类的 get_context 方法
		# 获取所有已发布的博客文章，按照发布日期降序排序
		blogpages = self.get_children().live().order_by('-first_published_at')
		context['blogpages'] = blogpages
		return context

class BlogTagIndexPage(Page):

    def get_context(self, request):

        # 过滤标签
        tag = request.GET.get('tag')
        blogpages = BlogPage.objects.filter(tags__name=tag) # 获取所有带有特定标签的博客文章

        # 更新模板上下文
        context = super().get_context(request)
        context['blogpages'] = blogpages
        return context



class BlogPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'BlogPage',
        related_name='tagged_items',# related_name 允许你从主模型反向查询所有相关的标签
        on_delete=models.CASCADE # 删除主模型时，中间模型的记录也会被删除。
    )


class BlogPage(Page):
	
	"""博客文章页面模型"""
	
	# 日期字段
	date = models.DateField("Post date")
	# 简介字段
	intro = models.CharField(max_length=250)
	# 博客文章的正文内容，使用 RichTextField 支持富文本编辑。
	body = RichTextField(blank=True)
	
	# 作者添加到 BlogPage 模型中，作为多对多字段
	authors = ParentalManyToManyField('blog.Author', blank=True)
	# ParentalManyToManyField：用于在两个模型之间建立多对多的关系，并且特别设计为与 Wagtail 的内联面板 (inline panels) 功能一起使用。
	
	# 添加标签
	tags = ClusterTaggableManager(through=BlogPageTag, blank=True)
	# ClusterTaggableManager：用于在模型中添加标签功能。它允许你为模型实例添加多个标签，并且可以与 Django 的 Taggit 库一起使用。
	# ClusterTaggableManager 可以确保当父模型被删除时，相关的标签条目也会被删除，从而避免数据一致性问题。 这通过与 ParentalKey 的结合来实现。
	# blank=True: 允许文章没有标签。
	
	
	# 添加 main_image 方法：
	def main_image(self):
		gallery_item = self.gallery_images.first() # 获取第一个图库图像
		if gallery_item:
			return gallery_item.image
		else:
			return None
	
	# 搜索索引配置
	# search_fields 属性定义哪些字段被添加到搜索索引以及如何对它们进行索引。
	# SearchField 添加一个用于全文搜索 FilterField 字段。
	# FilterField 添加一个用于过滤结果的字段。
	search_fields = Page.search_fields + [
	    index.SearchField('intro'), # 添加搜索字段
	    index.SearchField('body'),
	]
	
	# 主页的内容面板： intro 、date、 body。
	content_panels = Page.content_panels + [
		MultiFieldPanel([
			"date",
			FieldPanel("authors", widget=forms.CheckboxSelectMultiple),
			"tags", # 标签
		], heading="Blog information"),
		"date", "intro", "body","gallery_images"
			]
	# content_panels：主要用于 Page 模型的内容，例如正文
	# Page 模型通常代表网站上的一个完整页面，因此具有更多元数据和配置选项，如标题、slug、发布日期、SEO 描述等。
	# MultiFieldPanel：用于在管理界面中将多个字段组合在一起的一个面板类。它可以让你在编辑页面或片段时，将相关的字段组织成一个逻辑分组，使界面更加清晰和易于使用。
	# FieldPanel：用于在管理界面中显示和编辑模型中的单个字段。

class BlogPageGalleryImage(Orderable):
	"""博客文章的画廊图片模型"""
	
	# 从 Orderable 继承会向模型添加一个 sort_order 字段，以跟踪图库中图像的顺序。
	# ParentalKey：BlogPage 的 ParentalKey 将图库图像附加到特定页面。 ParentalKey 工作方式与 ForeignKey 类似，
	# 但它还将 BlogPageGalleryImage 定义为 BlogPage 模型的“子级”，因此在提交审核和跟踪修订历史等操作中，它被视为页面的基本部分。
	page = ParentalKey(BlogPage, on_delete=models.CASCADE, related_name='gallery_images')
	image = models.ForeignKey(
	    'wagtailimages.Image', on_delete=models.CASCADE, related_name='+'
	) # image 是 Wagtail 内置 Image 模型的 ForeignKey，用于存储实际图像。这在页面和图像之间建立了多对多关系。
	
	caption = models.CharField(blank=True, max_length=250) # 图库图像的标题
	# 将 InlinePanel 添加到 BlogPage.content_panels 使得图库图像可以在 BlogPage 的编辑界面上使用。
	panels = ["image", "caption"]
	
	
# register_snippet：用于注册一个片段 (snippet) 模型，使其可以在 Wagtail 后台的片段管理器中进行管理。
@register_snippet
class Author(models.Model):
	"""作者模型"""
	# 作者的名称
	name = models.CharField(max_length=255)
	
	# 作者的图像，使用 Wagtail 内置的 Image 模型
	author_image = models.ForeignKey(
	    'wagtailimages.Image', null=True, blank=True,
	    on_delete=models.SET_NULL, related_name='+'
	)
	
	# panels：适用于所有模型，包括片段 (snippets)。 片段通常是更小、更独立的数据块，不需要像 Page 模型那样复杂的管理界面。
	# 因此，片段的管理界面通常更简单，所有字段都显示在一个单独的面板中，而不需要标签页。
	panels = ["name", "author_image"]
	
	def __str__(self):
		return self.name
	
	class Meta:
		verbose_name_plural = 'Authors'
		

