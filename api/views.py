from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from .rag_engine import process_document, answer_query

class DocumentUploadView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file provided"}, status=400)
        
        try:
            if file_obj.name.lower().endswith('.pdf'):
                import pypdf
                pdf_reader = pypdf.PdfReader(file_obj)
                content = ""
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        content += text + "\n"
            else:
                content = file_obj.read().decode('utf-8')

            if not content.strip():
                return Response({"error": "No extractable text found. If this is a scanned PDF, OCR is required."}, status=400)

            doc_id = process_document(content, file_obj.name)
            return Response({"message": "Document processed", "doc_id": doc_id}, status=201)
        except UnicodeDecodeError:
            return Response({"error": "Only text files and PDFs are supported"}, status=400)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({"error": str(e)}, status=500)

class QueryView(APIView):
    def post(self, request, *args, **kwargs):
        query_text = request.data.get('query')
        if not query_text:
            return Response({"error": "No query provided"}, status=400)
        
        try:
            answer = answer_query(query_text)
            return Response({"query": query_text, "answer": answer}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
