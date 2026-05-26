import csv
import io
from datetime import datetime
from django.db import transaction
from .models import EmissionRecord, AuditLog

def process_sap_csv(file_obj, job):
    decoded_file = file_obj.read().decode('utf-8')
    reader = csv.DictReader(io.StringIO(decoded_file), delimiter=';')
    
    PLANT_LOOKUP = {'1001': 'Berlin Facility', '1002': 'Munich Facility', 'DE40': 'Frankfurt Logistics Hub'}

    with transaction.atomic():
        for row in reader:
            raw_payload = dict(row)
            
            menge_str = row.get('MENGE', '0').replace('.', '').replace(',', '.')
            quantity = float(menge_str)
            
            date_str = row.get('BUDAT')
            activity_date = datetime.strptime(date_str, '%d.%m.%Y').date()
            
            plant_code = row.get('WERKS')
            facility = PLANT_LOOKUP.get(plant_code, f"Unknown Plant ({plant_code})")
            
            unit = row.get('MEINS')
            if unit == 'GAL':
                quantity *= 3.78541 
                unit = 'L'
            
            EmissionRecord.objects.create(
                job=job, tenant=job.tenant, status='PENDING', scope_category='SCOPE_1',
                raw_payload=raw_payload, activity_date=activity_date, facility_or_location=facility,
                normalized_quantity=round(quantity, 2), normalized_unit=unit
            )

def process_utility_csv(file_obj, job):
    decoded_file = file_obj.read().decode('utf-8')
    reader = csv.DictReader(io.StringIO(decoded_file))

    with transaction.atomic():
        for row in reader:
            raw_payload = dict(row)
            
            start_date = datetime.strptime(row['Service Start'], '%m/%d/%Y').date()
            end_date = datetime.strptime(row['Service End'], '%m/%d/%Y').date()
            
            calculated_days = (end_date - start_date).days
            reported_days = int(row['Days'])
            
            status = 'PENDING'
            if row['Read Type'] == 'Estimated' or calculated_days != reported_days:
                status = 'FLAGGED'
            
            usage = float(row['Usage'])
            
            record = EmissionRecord.objects.create(
                job=job, tenant=job.tenant, status=status, scope_category='SCOPE_2',
                raw_payload=raw_payload, activity_date=end_date, facility_or_location=f"Meter: {row['Meter Num']}", 
                normalized_quantity=usage, normalized_unit=row['Unit']
            )
            
            if status == 'FLAGGED':
                AuditLog.objects.create(
                    tenant=job.tenant, record=record, previous_status='NEW', new_status='FLAGGED',
                    notes="System Auto-Flagged: Estimated reading or date mismatch detected."
                )

def process_navan_webhook(payload, job):
    trips = payload.get('trips', [])
    
    with transaction.atomic():
        for trip in trips:
            status = 'PENDING'
            trip_type = trip.get('type')
            details = trip.get('details', {})
            activity_date = datetime.strptime(trip['booking_date'], '%Y-%m-%d').date()
            
            quantity = None
            unit = None
            facility = None
            
            if trip_type == 'FLIGHT':
                facility = f"{details.get('origin_iata')} to {details.get('destination_iata')}"
                if 'distance_km' not in details:
                    status = 'FLAGGED'
            elif trip_type == 'GROUND':
                facility = details.get('provider')
                quantity = details.get('distance_km')
                unit = 'km'
            elif trip_type == 'HOTEL':
                facility = details.get('property_name')
                quantity = details.get('nights')
                unit = 'nights'
                
            record = EmissionRecord.objects.create(
                job=job, tenant=job.tenant, status=status, scope_category='SCOPE_3',
                raw_payload=trip, activity_date=activity_date, facility_or_location=facility,
                normalized_quantity=quantity, normalized_unit=unit
            )
            
            if status == 'FLAGGED':
                AuditLog.objects.create(
                    tenant=job.tenant, record=record, previous_status='NEW', new_status='FLAGGED',
                    notes="System Auto-Flagged: Missing flight distance requires manual IATA enrichment."
                )