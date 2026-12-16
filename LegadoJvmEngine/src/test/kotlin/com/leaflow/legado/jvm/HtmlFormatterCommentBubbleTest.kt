package com.leaflow.legado.jvm

import io.legado.app.utils.HtmlFormatter
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Regression coverage for the Leaflow HtmlFormatter seams:
 *  - native `<comment count="..." onClick="..."/>` paragraph bubbles must survive formatKeepImg;
 *  - inline `onClick` on source-provided card images must survive normalization;
 *  - legacy `src="data:...,{...}"` option payloads must remain intact.
 */
class HtmlFormatterCommentBubbleTest {

    @Test
    fun formatKeepImgPreservesNativeCommentBubbleTags() {
        val bubble = "<comment count=\"23\" onClick=\"java.startBrowser('https://example.com/qd/qddp.php?bookId=1&chapterId=2&paragraphId=7','起点段评')\"/>"
        val source = "<div rs-native>第一段正文。</div>\n<div rs-native>第二段正文。" + bubble + "尾巴</div>"
        val formatted = HtmlFormatter.formatKeepImg(source)
        assertTrue("native <comment> tag was stripped: $formatted", formatted.contains(bubble))
        assertFalse("div wrappers must still be stripped: $formatted", formatted.contains("<div"))
        assertTrue(formatted.contains("第一段正文。"))
        assertTrue(formatted.contains("尾巴"))
    }

    @Test
    fun formatKeepImgPreservesOnClickOnImages() {
        val onClick = "java.startBrowser('https://example.com/qd/zjs.php?bookId=1&chapterId=2','作家说')"
        val source = "<img src=\"data:image/svg+xml;base64,PHN2Zy8+\" onClick=\"$onClick\"/>"
        val formatted = HtmlFormatter.formatKeepImg(source)
        assertTrue(
            "normalized img must keep src: $formatted",
            formatted.startsWith("<img src=\"data:image/svg+xml;base64,PHN2Zy8+\"")
        )
        assertTrue(
            "normalized img must keep onClick: $formatted",
            formatted.contains("onClick=\"$onClick\"")
        )
    }

    @Test
    fun formatKeepImgPreservesLegacyInlineOptionClick() {
        val option = ",{\"style\":\"TEXT\",\"type\":\"qd\",\"click\":\"zsShowCmt('qd','1','2','3','0')\"}"
        val source = "<img src=\"data:image/svg+xml;base64,PHN2Zy8+$option\">"
        val formatted = HtmlFormatter.formatKeepImg(source)
        assertTrue(
            "legacy URL-option payload must stay in src: $formatted",
            formatted.contains(option)
        )
    }
}
