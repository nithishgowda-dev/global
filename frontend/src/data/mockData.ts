// PHASE 1 SYNTHETIC MOCK DATA — clearly marked for UI preview only (no real PHI).
export type UserRole = 'patient' | 'caregiver' | 'health_worker' | 'doctor' | 'admin';

export const MOCK_PATIENT = {
  id: 'pat-demo-001',
  name: 'Lakshmi Devi (Demo)',
  age: 64,
  sex: 'female',
  district: 'Mandya',
  state: 'Karnataka',
  bloodGroup: 'O+',
  assignedAsha: 'Meena Kumari (ASHA)',
};

export const MOCK_MEASUREMENTS = [
  { id: 'm1', date: '2026-11-28', type: 'blood_pressure', systolic: 132, diastolic: 84, flag: 'normal', citation: 'ICMR HTN Guidelines' },
  { id: 'm2', date: '2026-11-30', type: 'blood_pressure', systolic: 146, diastolic: 92, flag: 'caution', citation: 'WHO HEARTS 2021' },
  { id: 'm3', date: '2026-12-02', type: 'blood_pressure', systolic: 182, diastolic: 108, flag: 'urgent_review', citation: 'WHO HEARTS: Systolic >= 180 requires urgent doctor review' },
  { id: 'm4', date: '2026-12-04', type: 'blood_pressure', systolic: 138, diastolic: 88, flag: 'caution', citation: 'WHO HEARTS 2021' },
  { id: 'm5', date: '2026-12-05', type: 'blood_sugar', glucose: 118, context: 'fasting', flag: 'caution', citation: 'ICMR Diabetes Guidelines 2018' },
];

export const MOCK_REPORT_ITEMS = [
  { id: 'r1', rawName: 'Hemoglobin (Hb)', value: '10.4', unit: 'g/dL', refRange: '12.0 - 15.5 g/dL', status: 'low', confidence: 0.94, source: 'WHO Anemia Guideline 2024', confirmed: false },
  { id: 'r2', rawName: 'Fasting Blood Glucose', value: '118', unit: 'mg/dL', refRange: '70 - 99 mg/dL', status: 'high', confidence: 0.91, source: 'ICMR Type 2 Diabetes 2018', confirmed: false },
  { id: 'r3', rawName: 'Serum Creatinine', value: '0.9', unit: 'mg/dL', refRange: '0.6 - 1.1 mg/dL', status: 'normal', confidence: 0.89, source: 'NHP India Lab Reference', confirmed: false },
  { id: 'r4', rawName: 'XYZ-Lab-Code-99', value: '42', unit: 'U/L', refRange: 'N/A', status: 'not_interpreted', confidence: 0.62, source: 'Unrecognized test', confirmed: false },
];

export const MOCK_FACILITIES = [
  { id: 'f1', name: 'Mandya District Hospital', type: 'govt_hospital', district: 'Mandya', distanceKm: 3.2, lat: 12.5218, lng: 76.8951, phone: '08232-220108', emergency: true, verified: true, lastVerified: '2026-11-15', source: 'State Health Portal' },
  { id: 'f2', name: 'Kirugavalu PHC', type: 'phc', district: 'Mandya', distanceKm: 6.8, lat: 12.4412, lng: 77.0124, phone: '08231-245100', emergency: true, verified: true, lastVerified: '2026-11-10', source: 'NHM Facility Registry' },
  { id: 'f3', name: 'Gram Seva Jan Aushadhi Pharmacy', type: 'pharmacy', district: 'Mandya', distanceKm: 1.9, lat: 12.519, lng: 76.905, phone: '08232-233445', emergency: false, verified: false, lastVerified: null, source: 'OSM Overpass (Unverified)' },
];

export const MOCK_SCHEMES = [
  {
    id: 's1',
    name: 'Ayushman Bharat - PM-JAY',
    level: 'Central',
    summary: 'Health cover up to Rs. 5 lakh per family per year for secondary and tertiary hospitalization.',
    eligibility: 'SECC-listed rural & vulnerable families; senior citizens 70+ under Vaya Vandana extension.',
    url: 'https://pmjay.gov.in/',
    lastChecked: '2026-11-20',
  },
  {
    id: 's2',
    name: 'Janani Shishu Suraksha Karyakram (JSSK)',
    level: 'Central',
    summary: 'Free delivery, C-section, medicines, diagnostics, diet, and transport for pregnant women and sick newborns.',
    eligibility: 'All pregnant women delivering in public health institutions and sick infants up to 1 year.',
    url: 'https://nhm.gov.in/',
    lastChecked: '2026-11-20',
  },
  {
    id: 's3',
    name: 'e-Sanjeevani Telemedicine',
    level: 'Central',
    summary: 'Free doctor teleconsultation from home or via Ayushman Arogya Mandir.',
    eligibility: 'Open to all residents across India.',
    url: 'https://esanjeevani.mohfw.gov.in/',
    lastChecked: '2026-11-22',
  },
];

export const MOCK_CAMPS = [
  { id: 'c1', title: 'Village BP & Diabetes Screening Camp', district: 'Mandya', location: 'Kirugavalu Panchayat Hall', date: '2026-12-12 09:30', services: ['BP Check', 'Blood Sugar', 'Eye Check'], registered: 28, status: 'published' },
  { id: 'c2', title: 'Maternal & Child Nutrition Camp (PMSMA)', district: 'Mandya', location: 'Mandya CHC Courtyard', date: '2026-12-18 10:00', services: ['ANC Checkup', 'Iron Tablets', 'Immunization'], registered: 19, status: 'published' },
];

export const MOCK_LIBRARY = [
  { id: 'k1', title: 'Managing High Blood Pressure Safely', publisher: 'WHO / MoHFW', category: 'Heart & BP', season: 'All Year', url: 'https://www.nhp.gov.in/', summary: 'Reduce salt below 5g/day, walk 30 minutes daily, take prescribed medicines on time, and never stop BP tablets without asking your doctor.' },
  { id: 'k2', title: 'Monsoon Fever & Dengue Prevention', publisher: 'NCDC India', category: 'Seasonal', season: 'Monsoon', url: 'https://ncdc.mohfw.gov.in/', summary: 'Empty stagnant water every week, sleep under mosquito nets, drink boiled/clean water, and see a doctor promptly for high fever.' },
  { id: 'k3', title: 'Oral Rehydration Solution (ORS) for Diarrhea', publisher: 'ICMR / NHM', category: 'Child & Family', season: 'Summer', url: 'https://nhm.gov.in/', summary: 'Mix 1 packet of WHO-ORS in 1 litre of clean drinking water and give frequent small sips. Seek urgent care if child is lethargic or unable to drink.' },
];

export const MOCK_APPOINTMENTS = [
  { id: 'a1', patientName: 'Lakshmi Devi', doctorName: 'Dr. Ramesh Rao (PHC)', date: '2026-12-08 10:30', mode: 'teleconsult', status: 'accepted', reason: 'BP follow-up and lab report review' },
  { id: 'a2', patientName: 'Raju Gowda', doctorName: 'Dr. Anitha S (CHC)', date: '2026-12-09 11:00', mode: 'in_person', status: 'requested', reason: 'Persistent knee pain' },
];

export const MOCK_RECORDS = [
  { id: 'rec1', type: 'History', title: 'Hypertension Monitoring', date: '2026-10-12', summary: 'Started lifestyle dietary counselling at Kirugavalu PHC.' },
  { id: 'rec2', type: 'Allergy', title: 'Sulfonamide Antibiotics', date: '2024-05-03', summary: 'Reported skin rash (moderate severity). Avoid sulfa drugs.' },
  { id: 'rec3', type: 'Prescription', title: 'Amlodipine 5mg (Doctor-Entered)', date: '2026-11-01', summary: '1 tablet every morning after breakfast — prescribed by Dr. Ramesh Rao.' },
];

export const MOCK_CONSENTS = [
  { id: 'con1', recipient: 'Dr. Ramesh Rao (Kirugavalu PHC)', purpose: 'Doctor Consultation & Records', expiresAt: '2027-01-31', status: 'granted' },
  { id: 'con2', recipient: 'Suresh Kumar (Son - Caregiver)', purpose: 'Caregiver Delegated Access', expiresAt: '2027-06-30', status: 'granted' },
];

export const MOCK_ANALYTICS_AGGREGATES = [
  { group: 'Mandya Block A (n=42)', highBpPct: 24, highSugarPct: 16, visits: 118 },
  { group: 'Mandya Block B (n=31)', highBpPct: 19, highSugarPct: 13, visits: 86 },
  { group: 'Maddur Block C (n=27)', highBpPct: 28, highSugarPct: 21, visits: 94 },
  { group: 'Suppressed Group (<10 users)', highBpPct: null, highSugarPct: null, visits: null, suppressed: true },
];
