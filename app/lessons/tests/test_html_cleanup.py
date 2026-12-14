import unittest

from lessons.html_cleanup import clean_grammar_comment_html, clean_module_html


class ModuleHtmlCleanupTests(unittest.TestCase):
    def test_widget_untouched(self):
        src = "<p>[[widget:lesson_cover]]</p>"
        out, counts = clean_module_html(src)
        self.assertEqual(out, src)
        self.assertEqual(len(counts), 0)

    def test_soft_hyphens_and_split_span_and_soft_sign(self):
        src = (
            '<h4 style="text-align: center;"><span style="font-size:1.25em;">'
            "<strong>Smirn</strong></span>"
            '<span style="font-size:1.25em;"><strong>ovin pereh</strong></span></h4>\n'
            "<p>Tyt&ouml;&scaron;&shy;&scaron;y&ouml;&scaron;&scaron;&auml; "
            "Oks&rsquo;o mu&shy;žik&shy;kua</p>\n<p>&nbsp;</p>"
        )
        out, counts = clean_module_html(src)
        self.assertIn("<strong>Smirnovin pereh</strong>", out)
        self.assertIn("Tytöššyöššä Oksʼo mužikkua", out)
        self.assertNotIn("&shy;", out)
        self.assertFalse(out.endswith("<p>&nbsp;</p>"))
        self.assertEqual(counts["soft_hyphens"], 3)
        self.assertEqual(counts["split_word_span"], 1)
        self.assertEqual(counts["trailing_empty_p"], 1)

    def test_nested_strong_and_strong_around_img(self):
        src = (
            '<p><strong><strong><img alt="" src="/media/x.png" '
            'style="width: 517px; height: 359px;" /></strong></strong></p>\n'
            '<p><strong><span style="font-size:1.12em;">'
            "<strong>T&auml;yvenn&auml;</strong></span></strong></p>"
        )
        out, _ = clean_module_html(src)
        self.assertIn(
            '<p><img class="img-fluid" alt="" src="/media/x.png" '
            'style="width: 517px; height: auto; max-width: 100%;" /></p>',
            out,
        )
        self.assertIn(
            '<p><strong><span style="font-size:1.12em;">Täyvennä</span></strong></p>',
            out,
        )

    def test_table_legacy_attrs_classes_and_responsive_width(self):
        src = (
            '<table align="center" border="1" cellpadding="1" cellspacing="1" '
            'class="table-bordered" style="width: 800px"><tbody></tbody></table>'
        )
        out, _ = clean_module_html(src)
        self.assertEqual(
            out,
            '<table class="table table-bordered mx-auto" '
            'style="width: 100%; max-width: 800px;"><tbody></tbody></table>',
        )

    def test_figure_table_preserved_and_responsive(self):
        src = '<figure class="table" style="width:600px;"><table><tbody><tr><td>d’</td></tr></tbody></table></figure>'
        out, _ = clean_module_html(src)
        self.assertEqual(
            out,
            '<figure class="table" style="width: 100%; max-width: 600px;">'
            "<table><tbody><tr><td>dʼ</td></tr></tbody></table></figure>",
        )

    def test_style_block_preserved(self):
        src = (
            '<style type="text/css">#optionA:checked ~ #result1 { display: block; }</style>'
            "<p>Hyv&auml;&auml; p&auml;ivi&auml;</p>"
        )
        out, _ = clean_module_html(src)
        self.assertIn("#optionA:checked ~ #result1 { display: block; }", out)
        self.assertIn("Hyvää päiviä", out)

    def test_table_with_images_not_clamped(self):
        src = (
            '<table border="0" cellpadding="1" cellspacing="1" class="table table-borderless" '
            'style="width:500px;"><tbody><tr><td>'
            '<img alt="" src="/media/uploads/x.png" style="width: 180px; height: 101px;" />'
            "</td></tr></tbody></table>"
        )
        out, _ = clean_module_html(src)
        self.assertIn('style="width:500px;"', out)
        self.assertNotIn("max-width: 500px", out)
        self.assertNotIn("img-fluid", out)
        self.assertIn('style="width: 180px; height: 101px;"', out)

    def test_idempotency(self):
        src = (
            '<table align="center" border="0" cellpadding="1" cellspacing="1" '
            'style="width:500px;"><tr><td>Oks&rsquo;o &ndash; &scaron;ana</td></tr></table>'
            "<p>&nbsp;</p>"
        )
        once, _ = clean_module_html(src)
        twice, counts2 = clean_module_html(once)
        self.assertEqual(once, twice)
        self.assertEqual(len(counts2), 0)


class GrammarCommentHtmlCleanupTests(unittest.TestCase):
    def test_word_cleanup_and_soft_sign_vs_quotes(self):
        src = (
            '<p style="margin-bottom:13px"><b>Алфавит</b> знака &rsquo;, '
            "знака смягчения ’, "
            "<i><span>y</span></i>, <i>zel’onane</i> ‘зеленый’, "
            "<i>k&auml;zi</i> &lsquo;рука&rsquo;, "
            '<span lang="fi-FI"><i>Lihoslavl</i></span><i>&rsquo;</i>'
            '<span lang="fi-FI"><i>an</i></span>, '
            "gos&#39;t&#39;at &#39;гости&#39;, P&#39;otr</p>"
        )
        out, _ = clean_grammar_comment_html(src)
        self.assertEqual(
            out,
            "<p><strong>Алфавит</strong> знака ʼ, знака смягчения ʼ, "
            "<em>y</em>, <em>zelʼonane</em> ‘зеленый’, "
            "<em>käzi</em> ‘рука’, <em>Lihoslavlʼan</em>, "
            "gosʼtʼat ‘гости’, Pʼotr</p>",
        )

    def test_spacer_gif_and_stray_page_number(self):
        src = (
            '<p style="margin-bottom:13px"><strong>'
            '<img height="1" src="/media/uploads/x.gif" width="1" />'
            "</strong><b>📌 </b><strong>ПАРТИТИВ</strong> "
            "<i>ty&ouml;</i> (<i>tei</i>-) 79 &lsquo;вы&rsquo;</p>"
        )
        out, counts = clean_grammar_comment_html(src)
        self.assertNotIn("<img", out)
        self.assertIn("<strong>📌 ПАРТИТИВ</strong>", out)
        self.assertIn("<em>työ</em> (<em>tei</em>-) ‘вы’", out)
        self.assertEqual(counts["gc_spacer_gif"], 1)
        self.assertEqual(counts["gc_stray_page_num"], 1)

    def test_hard_br_unwrapped_but_dash_list_preserved(self):
        prose = (
            "<p>Окончанием падежа является -na. Показатель<br />\n"
            "присоединяется к основе слова и служит<br />\n"
            "для выражения профессии или вида деятельности<br />\n"
            "человека в предложении.<br />\n"
            "<br />\n"
            "Окончанием транслатива является -ksi, который<br />\n"
            "присоединяется к слабой основе.</p>"
        )
        out_prose, counts = clean_grammar_comment_html(prose)
        self.assertEqual(out_prose.count("<p>"), 2)
        self.assertNotIn("<br", out_prose)
        self.assertGreater(counts["gc_unwrapped_br"], 0)

        dash_list = (
            "<p>&ndash; <i>alda</i> &lsquo;из-под&rsquo;,<br />\n"
            "&ndash; <i>aloh</i> &lsquo;за&rsquo;,<br />\n"
            "&ndash; <i>eičči</i> &lsquo;вместо&rsquo;,<br />\n"
            "&ndash; <i>j&auml;lgeh</i> &lsquo;после&rsquo;,<br />\n"
            "&ndash; <i>kautti</i> &lsquo;через&rsquo;.</p>"
        )
        out_list, counts_list = clean_grammar_comment_html(dash_list)
        self.assertEqual(out_list.count("<br />"), 4)
        self.assertEqual(counts_list["gc_unwrapped_br"], 0)
