# Setup Commands - Copy & Paste

## Step 1: Create .NET Backend

```bash
# Navigate to project root
cd C:\Users\krack\source\repos\myStockHelper

# Create .NET Web API project
dotnet new webapi -n MyStockHelper.API -f net8.0

# Navigate into API project
cd MyStockHelper.API

# Add NuGet packages
dotnet add package Newtonsoft.Json
dotnet add package CsvHelper
dotnet add package EPPlus
dotnet add package RestSharp

# Create folder structure
mkdir Controllers
mkdir Services
mkdir Models

# Test build
dotnet build
```

## Step 2: Create React Frontend

```bash
# Navigate back to project root
cd C:\Users\krack\source\repos\myStockHelper

# Create React app
npx create-react-app my-stock-helper-frontend --template typescript

# Navigate into frontend
cd my-stock-helper-frontend

# Install dependencies
npm install axios
npm install @mui/material @emotion/react @emotion/styled
npm install @mui/x-data-grid
npm install react-router-dom

# Test build
npm start
```

## Step 3: Verify Setup

```bash
# In one terminal - Backend
cd MyStockHelper.API
dotnet run
# Should start on http://localhost:5000 or https://localhost:5001

# In another terminal - Frontend
cd my-stock-helper-frontend
npm start
# Should start on http://localhost:3000
```

## Step 4: Git Setup

```bash
# Create .gitignore in project root
cat > .gitignore << 'EOF'
# .NET
**/bin/
**/obj/
*.user
*.suo
*.cache
.vs/
*.csproj.user

# React
node_modules/
build/
.DS_Store
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Python (keep old files)
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# IDE
.idea/
.vscode/
*.swp
*.swo
*~

# OS
Thumbs.db
EOF

# Stage files
git add .

# Commit
git commit -m "Add React/.NET conversion setup"

# Push
git push
```

## Step 5: Project Structure Verification

After setup, your structure should look like:

```
myStockHelper/
├── MyStockHelper.API/
│   ├── Controllers/
│   ├── Services/
│   ├── Models/
│   ├── Program.cs
│   └── MyStockHelper.API.csproj
├── my-stock-helper-frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.tsx
│   └── package.json
├── components/ (old Python files - keep for reference)
├── app.py (old Python file - keep for reference)
├── CONVERSION_STEPS.md
├── CODE_EXAMPLES.md
├── QUICK_START_CHECKLIST.md
└── SETUP_COMMANDS.md
```

## Step 6: Initial Backend Configuration

Edit `MyStockHelper.API/Program.cs`:

```csharp
var builder = WebApplication.CreateBuilder(args);

// Add services
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

// Add CORS
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowReactApp", policy =>
    {
        policy.WithOrigins("http://localhost:3000")
              .AllowAnyHeader()
              .AllowAnyMethod();
    });
});

var app = builder.Build();

// Configure HTTP pipeline
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseCors("AllowReactApp");
app.UseAuthorization();
app.MapControllers();

app.Run();
```

## Step 7: Initial Frontend API Service

Create `my-stock-helper-frontend/src/services/api.ts`:

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
```

## Next Steps

1. Follow `QUICK_START_CHECKLIST.md` for implementation order
2. Refer to `CODE_EXAMPLES.md` for code samples
3. Check `CONVERSION_STEPS.md` for detailed explanations


