from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Tenant, IngestionJob, EmissionRecord
from .services import process_sap_csv, process_utility_csv, process_navan_webhook

# Helper to get or create our single prototype tenant
def get_prototype_tenant():
    tenant, _ = Tenant.objects.get_or_create(name="Acme Corp Prototype")
    return tenant

class SAPUploadView(APIView):
    def post(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        tenant = get_prototype_tenant()
        job = IngestionJob.objects.create(tenant=tenant, source_type='SAP_CSV')
        process_sap_csv(file_obj, job)
        
        return Response({"message": "SAP data ingested successfully", "job_id": job.id}, status=status.HTTP_201_CREATED)

class UtilityUploadView(APIView):
    def post(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        tenant = get_prototype_tenant()
        job = IngestionJob.objects.create(tenant=tenant, source_type='UTILITY_CSV')
        process_utility_csv(file_obj, job)
        
        return Response({"message": "Utility data ingested successfully", "job_id": job.id}, status=status.HTTP_201_CREATED)

class NavanWebhookView(APIView):
    def post(self, request):
        payload = request.data
        if not payload:
            return Response({"error": "No payload provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        tenant = get_prototype_tenant()
        job = IngestionJob.objects.create(tenant=tenant, source_type='NAVAN_API')
        process_navan_webhook(payload, job)
        
        return Response({"message": "Webhook processed successfully", "job_id": job.id}, status=status.HTTP_201_CREATED)

class DashboardDataView(APIView):
    def get(self, request):
        # A simple endpoint to feed your React dashboard
        records = EmissionRecord.objects.all().values(
            'id', 'status', 'scope_category', 'activity_date', 
            'facility_or_location', 'normalized_quantity', 'normalized_unit'
        ).order_by('-activity_date')
        return Response(list(records), status=status.HTTP_200_OK)