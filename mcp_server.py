from pydantic import Field
from mcp.server.fastmcp import FastMCP
import base
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

#Write a tool to read a doc
@mcp.tool(
    name="read_doc_contents",
    description="Read contents of document and return it as string"
)
def read_document(
    doc_id: str=Field(description="Id of document to read")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]
#Write a tool to edit a doc
@mcp.tool(
    name="edit_doc",
    description="Edit a document by replacing a string in the document's content with a new string"
)
def edit_doc(
    doc_id:str=Field(description="Id of document to edit"),
    old_str:str=Field(description="The text to replace. Must match exactly including whitespace"),
    new_str:str=Field(description="The new text to insert in place of the old text")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

#Write a resource to return all doc id's
@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    return list(docs.keys())

#Write a resource to return the contents of a particular doc
@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with ID {doc_id} not found")
    return docs[doc_id]

#Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format."
)
def format_document(
    doc_id: str = Field(description="ID of the document to format"),
) -> list[base.Message]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.
    The id of the document you need to reformat is:
    <document_id>
    {doc_id}
    </document_id>
    Add in headers, bullet points, tables, etc as necessary. Feel free to add in extra text, but don't change the meaning of the report.
    Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
    """

    return [base.UserMessage(prompt)]

#Write a prompt to summarize a doc
@mcp.prompt(
    name="summarize",
    description="Summarizes contents of document"
)
def summarize_document(
    doc_id: str = Field(description="ID of document to summarize")
) -> list[base.Message]:
    prompt = f"""
    Your goal is to summarize a document.
    The ID of the document you need to summarize is:
    <document_id>
    {doc_id}
    </document_id>
    Summarize the document in a concise way, highlighting key points and ideas, but do not change the meaning of the document. 
    Use the 'edit_document' tool to edit the document, and after editing do not explain your changes.
    """

if __name__ == "__main__":
    mcp.run(transport="stdio")
