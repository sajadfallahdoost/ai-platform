# AI Platform Aggregator Backend

A comprehensive Django REST API backend for an AI platform that aggregates multiple AI services (OpenAI, Anthropic, Google, etc.) into a unified platform.

## Features

- **Multi-AI Provider Integration**: Support for OpenAI, Anthropic, Google AI, and more
- **User Management**: Authentication, organizations, API keys
- **Subscription System**: Flexible plans with credit-based billing
- **Conversation Management**: Chat with different AI models
- **Bot Templates**: User-created AI personas and custom prompts
- **Billing & Payments**: Stripe integration, coupons, invoices
- **Support System**: Tickets and audit logging
- **API Documentation**: Swagger/OpenAPI documentation

## Tech Stack

- **Django 4.2** - Web framework
- **Django REST Framework** - API framework
- **PostgreSQL** - Database
- **Redis** - Caching and Celery
- **Celery** - Background tasks
- **Stripe** - Payment processing
- **OpenAI/Anthropic APIs** - AI providers

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL
- Redis
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-platform-backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment setup**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

### API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **API Schema**: http://localhost:8000/api/schema/

## Project Structure

```
ai_platform/
├── ai_platform/          # Main Django project
│   ├── settings.py       # Django settings
│   ├── urls.py           # URL configuration
│   └── admin.py          # Admin configuration
├── apps/                 # Django applications
│   ├── accounts/         # User management
│   ├── organizations/    # Team management
│   ├── subscriptions/    # Plans and billing
│   ├── providers/        # AI model providers
│   ├── conversations/    # Chat functionality
│   ├── billing/          # Payments and invoices
│   ├── bots/             # User-created AI personas
│   └── support/          # Support tickets
├── requirements.txt      # Python dependencies
└── manage.py            # Django management script
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register/` - User registration
- `POST /api/v1/auth/login/` - User login
- `GET /api/v1/auth/profile/` - User profile
- `GET /api/v1/auth/api-keys/` - API key management

### Organizations
- `GET /api/v1/organizations/` - List organizations
- `POST /api/v1/organizations/` - Create organization
- `GET /api/v1/organizations/{id}/` - Organization detail

### Subscriptions
- `GET /api/v1/plans/` - List subscription plans
- `GET /api/v1/subscriptions/` - User subscriptions
- `POST /api/v1/subscriptions/` - Create subscription
- `GET /api/v1/wallet/` - User wallet

### AI Models
- `GET /api/v1/models/` - List available models
- `GET /api/v1/models/available/` - User's available models
- `GET /api/v1/providers/` - List AI providers

### Conversations
- `GET /api/v1/conversations/` - List conversations
- `POST /api/v1/conversations/` - Create conversation
- `POST /api/v1/conversations/{id}/send/` - Send message
- `GET /api/v1/conversations/{id}/messages/` - List messages

### Bot Templates
- `GET /api/v1/bot-templates/` - List bot templates
- `POST /api/v1/bot-templates/` - Create bot template
- `POST /api/v1/bot-templates/{id}/fork/` - Fork bot template

### Billing
- `GET /api/v1/payments/` - List payments
- `GET /api/v1/invoices/` - List invoices
- `GET /api/v1/coupons/` - List coupons

### Support
- `GET /api/v1/tickets/` - List support tickets
- `POST /api/v1/tickets/` - Create support ticket
- `GET /api/v1/audit-logs/` - List audit logs

## Database Schema

The project uses a comprehensive database schema with the following main entities:

- **Users**: Authentication and user profiles
- **Organizations**: Team management
- **Plans & Subscriptions**: Billing and access control
- **Providers & Models**: AI service integration
- **Conversations & Messages**: Chat functionality
- **Wallets & Transactions**: Credit system
- **Bot Templates**: User-created AI personas
- **Support & Audit**: Customer support and logging

## Configuration

### Environment Variables

Key environment variables to configure:

```bash
# Database
DB_NAME=ai_platform
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# AI Provider API Keys
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_APPLICATION_CREDENTIALS=path-to-google-credentials

# Payment Processing
STRIPE_SECRET_KEY=your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=your-stripe-publishable-key

# Redis
REDIS_URL=redis://localhost:6379/1
CELERY_BROKER_URL=redis://localhost:6379/0
```

### AI Provider Setup

1. **OpenAI**: Get API key from https://platform.openai.com/
2. **Anthropic**: Get API key from https://console.anthropic.com/
3. **Google AI**: Set up service account and download credentials

### Payment Setup

1. Create Stripe account at https://stripe.com/
2. Get API keys from Stripe dashboard
3. Configure webhook endpoints for payment events

## Development

### Running Tests

```bash
python manage.py test
```

### Database Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Background Tasks

Start Celery worker for background tasks:

```bash
celery -A ai_platform worker -l info
```

### Admin Interface

Access Django admin at http://localhost:8000/admin/ with superuser credentials.

## Deployment

### Production Settings

For production deployment:

1. Set `DEBUG=False`
2. Configure proper database and Redis
3. Set up static file serving
4. Configure email settings
5. Set up monitoring and logging

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation
