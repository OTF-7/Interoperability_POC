#!/bin/bash

# Healthcare Interoperability PoC - Test Examples
# This script demonstrates both sync and async integration modes

set -e

echo "🏥 Healthcare Interoperability PoC - Test Suite"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Base URLs
API_GATEWAY="http://localhost:8000"
PATIENT_SERVICE="http://localhost:8001"
APPOINTMENT_SERVICE="http://localhost:8002"
MIRTH_SIMULATOR="http://localhost:8003"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check service health
check_health() {
    local service_name=$1
    local url=$2
    
    print_status "Checking $service_name health..."
    
    if curl -s -f "$url/health" > /dev/null; then
        print_success "$service_name is healthy"
        return 0
    else
        print_error "$service_name is not responding"
        return 1
    fi
}

# Function to wait for services
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if check_health "API Gateway" "$API_GATEWAY" && \
           check_health "Patient Service" "$PATIENT_SERVICE" && \
           check_health "Appointment Service" "$APPOINTMENT_SERVICE" && \
           check_health "Mirth Simulator" "$MIRTH_SIMULATOR"; then
            print_success "All services are ready!"
            return 0
        fi
        
        print_warning "Attempt $attempt/$max_attempts - Services not ready, waiting 5 seconds..."
        sleep 5
        ((attempt++))
    done
    
    print_error "Services failed to start within expected time"
    exit 1
}

# Function to test sync mode
test_sync_mode() {
    echo ""
    echo "🔄 Testing Synchronous Mode"
    echo "============================"
    
    print_status "Creating patient in sync mode..."
    PATIENT_RESPONSE=$(curl -s -X POST "$API_GATEWAY/patients" \
        -H "Content-Type: application/json" \
        -d '{
            "first_name": "Omar",
            "last_name": "Taha",
            "date_of_birth": "1999-08-26",
            "gender": "male",
            "email": "omartaha.tech7@gmail.com",
            "phone": "+1-555-0123"
        }')
    
    echo "Response: $PATIENT_RESPONSE"
    
    if echo "$PATIENT_RESPONSE" | grep -q '"mode": "sync"'; then
        print_success "Patient created successfully in sync mode"
    else
        print_error "Sync mode test failed"
    fi
    
    print_status "Creating appointment in sync mode..."
    APPOINTMENT_RESPONSE=$(curl -s -X POST "$API_GATEWAY/appointments" \
        -H "Content-Type: application/json" \
        -d '{
            "patient_id": 1,
            "appointment_date": "2024-02-15T10:00:00Z",
            "service_type": "General Consultation",
            "status": "scheduled"
        }')
    
    echo "Response: $APPOINTMENT_RESPONSE"
    
    if echo "$APPOINTMENT_RESPONSE" | grep -q '"mode": "sync"'; then
        print_success "Appointment created successfully in sync mode"
    else
        print_error "Sync appointment test failed"
    fi
}

# Function to test async mode
test_async_mode() {
    echo ""
    echo "⚡ Testing Asynchronous Mode"
    echo "============================"
    
    print_status "Switching to async mode..."
    # Note: In real scenario, you'd restart services with INTEGRATION_MODE=async
    
    print_status "Creating patient in async mode..."
    PATIENT_RESPONSE=$(curl -s -X POST "$API_GATEWAY/patients" \
        -H "Content-Type: application/json" \
        -d '{
            "first_name": "Sarah",
            "last_name": "Johnson",
            "date_of_birth": "1985-03-12",
            "gender": "female",
            "email": "sarah.johnson@example.com",
            "phone": "+1-555-0456"
        }')
    
    echo "Response: $PATIENT_RESPONSE"
    
    # Check if response indicates async processing
    if echo "$PATIENT_RESPONSE" | grep -q '"mode": "async"' || echo "$PATIENT_RESPONSE" | grep -q "submitted"; then
        print_success "Patient request submitted for async processing"
    else
        print_warning "Response doesn't clearly indicate async mode (might be in sync mode)"
    fi
    
    print_status "Creating appointment in async mode..."
    APPOINTMENT_RESPONSE=$(curl -s -X POST "$API_GATEWAY/appointments" \
        -H "Content-Type: application/json" \
        -d '{
            "patient_id": 2,
            "appointment_date": "2024-02-20T14:30:00Z",
            "service_type": "Follow-up",
            "status": "scheduled"
        }')
    
    echo "Response: $APPOINTMENT_RESPONSE"
    
    if echo "$APPOINTMENT_RESPONSE" | grep -q '"mode": "async"' || echo "$APPOINTMENT_RESPONSE" | grep -q "submitted"; then
        print_success "Appointment request submitted for async processing"
    else
        print_warning "Response doesn't clearly indicate async mode (might be in sync mode)"
    fi
}

# Function to test FHIR transformations
test_fhir_transformations() {
    echo ""
    echo "🔄 Testing FHIR Transformations"
    echo "==============================="
    
    print_status "Testing patient FHIR transformation..."
    FHIR_PATIENT=$(curl -s -X POST "$MIRTH_SIMULATOR/transform/patient" \
        -H "Content-Type: application/json" \
        -d '{
            "first_name": "Omar",
            "last_name": "Taha",
            "date_of_birth": "1999-08-26",
            "gender": "male",
            "email": "omartaha.tech7@gmail.com"
        }')
    
    echo "FHIR Patient Response:"
    echo "$FHIR_PATIENT" | python3 -m json.tool 2>/dev/null || echo "$FHIR_PATIENT"
    
    if echo "$FHIR_PATIENT" | grep -q '"resourceType": "Patient"'; then
        print_success "Patient FHIR transformation successful"
    else
        print_error "Patient FHIR transformation failed"
    fi
    
    print_status "Testing appointment FHIR transformation..."
    FHIR_APPOINTMENT=$(curl -s -X POST "$MIRTH_SIMULATOR/transform/appointment" \
        -H "Content-Type: application/json" \
        -d '{
            "patient_id": 1,
            "appointment_date": "2024-03-01T09:00:00Z",
            "service_type": "Cardiology Consultation",
            "status": "scheduled"
        }')
    
    echo "FHIR Appointment Response:"
    echo "$FHIR_APPOINTMENT" | python3 -m json.tool 2>/dev/null || echo "$FHIR_APPOINTMENT"
    
    if echo "$FHIR_APPOINTMENT" | grep -q '"resourceType": "Appointment"'; then
        print_success "Appointment FHIR transformation successful"
    else
        print_error "Appointment FHIR transformation failed"
    fi
}

# Function to test direct service endpoints
test_direct_services() {
    echo ""
    echo "🔍 Testing Direct Service Endpoints"
    echo "==================================="
    
    print_status "Getting all patients..."
    PATIENTS=$(curl -s "$PATIENT_SERVICE/patients")
    echo "Patients: $PATIENTS"
    
    print_status "Getting all appointments..."
    APPOINTMENTS=$(curl -s "$APPOINTMENT_SERVICE/appointments")
    echo "Appointments: $APPOINTMENTS"
    
    print_status "Searching patients by name..."
    SEARCH_RESULT=$(curl -s "$PATIENT_SERVICE/patients/search/by-name?first_name=Omar")
    echo "Search Result: $SEARCH_RESULT"
}

# Function to test system configuration
test_configuration() {
    echo ""
    echo "⚙️  Testing System Configuration"
    echo "==============================="
    
    print_status "Getting API Gateway configuration..."
    CONFIG=$(curl -s "$API_GATEWAY/config")
    echo "Configuration: $CONFIG"
    
    print_status "Getting Mirth Simulator status..."
    STATUS=$(curl -s "$MIRTH_SIMULATOR/status")
    echo "Mirth Status: $STATUS"
}

# Function to demonstrate error handling
test_error_handling() {
    echo ""
    echo "❌ Testing Error Handling"
    echo "========================"
    
    print_status "Testing invalid patient creation..."
    ERROR_RESPONSE=$(curl -s -X POST "$API_GATEWAY/patients" \
        -H "Content-Type: application/json" \
        -d '{"invalid": "data"}')
    echo "Error Response: $ERROR_RESPONSE"
    
    print_status "Testing non-existent patient retrieval..."
    NOT_FOUND=$(curl -s "$PATIENT_SERVICE/patients/999")
    echo "Not Found Response: $NOT_FOUND"
}

# Main execution
main() {
    echo "Starting Healthcare Interoperability PoC Tests..."
    echo ""
    
    # Wait for all services to be ready
    wait_for_services
    
    # Run tests
    test_sync_mode
    test_async_mode
    test_fhir_transformations
    test_direct_services
    test_configuration
    test_error_handling
    
    echo ""
    echo "🎉 Test Suite Completed!"
    echo "======================="
    print_success "All tests have been executed. Check the output above for results."
    
    echo ""
    echo "📋 Quick Commands for Manual Testing:"
    echo "====================================="
    echo "# Check service health:"
    echo "curl $API_GATEWAY/health"
    echo ""
    echo "# Create a patient:"
    echo "curl -X POST $API_GATEWAY/patients -H 'Content-Type: application/json' -d '{\"first_name\":\"Omar\",\"last_name\":\"Taha\",\"date_of_birth\":\"1999-08-26\",\"gender\":\"male\"}'"
    echo ""
    echo "# Create an appointment:"
    echo "curl -X POST $API_GATEWAY/appointments -H 'Content-Type: application/json' -d '{\"patient_id\":1,\"appointment_date\":\"2024-02-15T10:00:00Z\",\"service_type\":\"Consultation\"}'"
    echo ""
    echo "# View RabbitMQ Management UI:"
    echo "open http://localhost:15672 (guest/guest)"
}

# Run main function
main "$@"