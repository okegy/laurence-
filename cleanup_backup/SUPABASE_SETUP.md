# Supabase Configuration for OmniFair AI

## Project Setup Instructions

1. **Create Supabase Project:**
   - Go to https://supabase.com
   - Sign up/in and create a new project
   - Choose your organization and region

2. **Run the Migration:**
   - In your Supabase project dashboard, go to SQL Editor
   - Copy and paste the contents of `supabase/migrations/001_initial_schema.sql`
   - Run the SQL to create all tables and seed initial data

3. **Configure Authentication:**
   - Go to Authentication > Settings
   - Enable Email signup/signin
   - Configure site URL for your frontend

## Environment Variables

Add these to your `.env` file:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# For local development, you can use:
# SUPABASE_URL=http://localhost:54321
# SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0
```

## Database Structure Overview

### Core Tables:
- **user**: Authentication and user roles (admin, dispatcher, driver)
- **driver**: Driver profiles with vehicle and location info
- **delivery**: Delivery requests with addresses and package details
- **assignment**: Driver-delivery assignments with pay calculations
- **fairness_metric**: Driver fairness scores and workload metrics
- **audit_log**: System actions and decision tracking

### Key Features:
- Row Level Security (RLS) policies for data protection
- Automatic timestamp updates
- Proper foreign key relationships
- Indexes for performance optimization
- Enum types for data consistency

## Default Demo Accounts

After migration, you'll have these accounts ready:

### Admin Account:
- Email: admin@omnifair.ai
- Password: admin123
- Role: Administrator with full system access

### Dispatcher Account:
- Email: dispatcher@omnifair.ai  
- Password: dispatch123
- Role: Dispatcher with assignment and delivery management

### Driver Account:
- Email: driver@omnifair.ai
- Password: driver123
- Role: Driver with assignment acceptance and status updates

## Sample Data Included

The migration includes:
- 1 sample driver (John Smith)
- 3 sample deliveries with different priorities
- Basic fairness metrics structure ready for ML training

## Next Steps

1. Update your application code to use Supabase client instead of direct PostgreSQL
2. Configure the Supabase authentication in your frontend
3. Test the login functionality with the demo credentials
4. Begin populating with real delivery data for ML training

The system is now ready for production use with Supabase!