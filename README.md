# HydraAuth Dashboard - JSONBin Integration

Flask-based admin panel with JSONBin cloud storage for user management.

## Features
✅ User Management (Add, View, Delete)
✅ Data persistence with JSONBin API
✅ Beautiful responsive UI
✅ Real-time updates
✅ Session-based authentication

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. JSONBin Configuration
The app is already configured with your JSONBin credentials:
- **API Key**: `$2a$10$1hGEnwMBNYMxDDpusWcYwuD/BD4GDq9oyvg/1DdqhkuubiuEanqgq`
- **Bin ID**: `6857a2818960c979a5aee560`

### 3. Run the Application
```bash
python app.py
```

The app will start at: `http://127.0.0.1:5000`

## Login Credentials
- **Username**: `admin`
- **Password**: `1234`

## Project Structure
```
.
├── app.py                  # Flask backend with JSONBin integration
├── requirements.txt        # Python dependencies
├── templates/
│   ├── index.html         # Main dashboard (updated with API calls)
│   └── login.html         # Login page
└── README.md              # This file
```

## How It Works

### Backend (app.py)
- **Flask Routes**: Login, logout, home page
- **API Endpoints**:
  - `GET /api/users` - Fetch all users from JSONBin
  - `POST /api/users` - Add new user to JSONBin
  - `DELETE /api/users/<username>` - Delete user from JSONBin
  - `PUT /api/users/<username>` - Update user in JSONBin

### Frontend (index.html)
- Fetches users from backend API on page load
- All user operations (add/delete) sync with JSONBin
- Real-time UI updates after each operation

### Data Storage
All user data is stored in JSONBin cloud storage in this format:
```json
{
  "users": [
    {
      "Username": "john_doe",
      "Status": "Active",
      "CreatedAt": "2024-01-15",
      "Expiry": "2025-01-15",
      "HWID": "ABC123"
    }
  ]
}
```

## API Usage Examples

### Get All Users
```javascript
fetch('/api/users')
  .then(response => response.json())
  .then(users => console.log(users));
```

### Add New User
```javascript
fetch('/api/users', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    Username: "new_user",
    Status: "Active",
    CreatedAt: "2024-02-12",
    Expiry: "2025-02-12",
    HWID: null
  })
});
```

### Delete User
```javascript
fetch('/api/users/john_doe', {
  method: 'DELETE'
});
```

## Notes
- Session management uses `session['user']`
- Secret key should be changed in production
- All API calls require authentication (login)
- Data persists across server restarts via JSONBin

## Troubleshooting

### If users are not loading:
1. Check JSONBin credentials in `app.py`
2. Verify internet connection (JSONBin API requires network)
3. Check browser console for API errors

### If login fails:
- Make sure you're using: `admin` / `1234`
- Check Flask console for errors

## Future Enhancements
- [ ] User role management
- [ ] Password hashing
- [ ] Search/filter users
- [ ] Export user data
- [ ] Email notifications
- [ ] 2FA authentication
