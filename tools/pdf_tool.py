import markdown
from weasyprint import HTML


def create_pdf(markdown_text: str) -> str:
    """
    Convert markdown newsletter into a PDF file.

    Args:
        markdown_text: Markdown formatted newsletter text

    Returns:
        Path to the generated PDF file
    """

    html = markdown.markdown(markdown_text)

    output_path = "output/fmcg_newsletter.pdf"

    HTML(string=html).write_pdf(output_path)

    return f"PDF generated at {output_path}"