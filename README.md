# 🏡 INTERIOR DECOR ASSISTANT
### AI-Powered Interior Design & Customer Inquiry Management Platform

INTERIOR DECOR is an AI-powered interior design platform built using **Streamlit and Google Gemini API**. It helps customers explore interior design collections, discover design ideas, submit inquiries, and book appointments.

The platform also provides an AI-powered interior design assistant and an admin dashboard to manage customer inquiries and appointments. Customer data is stored in Google Sheets, with automatic email confirmations through Gmail SMTP.

---

## 🚀 Live Demo

🌐 **Live Application:** https://interior-decor-assistant-danau7rrjviyvt2qopg6hg.streamlit.app/

---

## ✨ Key Features

### 🏠 1. Home Dashboard
- Attractive and user-friendly interface.
- Explore interior design services.
- Navigate through different platform sections.

### 🎨 2. Interior Design Catalogue
- Explore interior designs across multiple categories.
- Supports a catalogue of 1,000+ designs.
- Each design has a unique Secret Design Code.
- Browse designs with images and descriptions.
- Design catalogue managed through CSV files.

### 📝 3. Customer Inquiry Management
Two types of inquiry forms:

**General Inquiry**
- Customer name and contact details.
- Property type and requirements.
- Interior design preferences.
- Budget and project timeline.

**Design-Specific Inquiry**
- Submit an inquiry for a selected design.
- Enter the unique Secret Design Code.
- Share project requirements and contact details.

### 📅 4. Appointment Booking
- Customers can request appointments.
- Submit preferred appointment details.
- Admin can manage appointment requests.

### 🤖 5. AI Interior Design Assistant
- Powered by Google Gemini API.
- Answers interior design-related questions.
- Provides design ideas and suggestions.
- Helps customers understand interior design concepts.

### 🔐 6. Admin Dashboard
- Secure admin login.
- Manage customer inquiries.
- View general and design-specific inquiries.
- Manage appointment requests.
- Access stored customer information.

### 📧 7. Automated Email Notifications
- Gmail SMTP integration.
- Automatic customer confirmation email after inquiry submission.
- Includes a unique inquiry reference ID.
- Provides relevant submitted inquiry details.

### ☁️ 8. Cloud Data Storage
- Google Sheets integration.
- Customer inquiry records.
- Appointment information.
- Centralized cloud-based data management.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application and user interface |
| Google Gemini API | AI interior design assistant |
| Google Sheets API | Cloud data storage |
| Gmail SMTP | Automated email notifications |
| CSV | Interior design catalogue |
| Unsplash API | Interior design images |
| Git & GitHub | Version control and source code hosting |
| Streamlit Community Cloud | Application deployment |

---

## 🏗️ Project Architecture

```text
                  CUSTOMER
                     |
                     v
              STREAMLIT APP
                     |
          +----------+----------+
          |          |          |
          v          v          v
       Design     Inquiry     AI Assistant
      Catalogue    Forms       Gemini API
          |          |
          |          v
          |     Google Sheets
          |          |
          |          v
          |      Gmail SMTP
          |          |
          |          v
          |   Customer Email
          |
          v
       CSV Files

              ADMIN DASHBOARD
                     |
                     v
                Google Sheets
```

---

## 📂 Project Structure

```text
INTERIOR-DECOR/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── sample_designs.csv
│
├── services/
│   ├── catalogue.py
│   ├── email_service.py
│   ├── gemini_service.py
│   ├── images.py
│   └── sheets.py
│
├── .gitignore
├── README.md
├── admin.py
├── app.py
├── requirements.txt
└── views.py
```

*The structure above represents the intended project organization; filenames may vary with the actual repository.*

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/abhishekakhand737/Interior-Decor-Assistant.git
```

### 2. Navigate to Project Directory

```bash
cd Interior-Decor-Assistant
```

### 3. Create Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Secrets

Create the secrets file:

```bash
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
```

Add your actual API credentials and configuration values.

**Required configuration:**
- Google Gemini API Key
- Google Sheets Service Account Credentials
- Google Spreadsheet ID
- Gmail SMTP Configuration
- Unsplash Access Key (if using Unsplash integration)

Never upload your actual API keys, passwords, or service account credentials to GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

---

## 📊 Google Sheets Database

Google Sheets is used as the cloud-based database for storing customer and business information.

**Database Name:** `INTERIOR_DECOR_DATABASE`

The application is configured to initialize its required worksheets and headers on first run.

Share the spreadsheet with your Google Service Account email address and provide Editor access.

---

## 🎨 Design Catalogue Management

The design catalogue is maintained using CSV files.

**File:** `data/sample_designs.csv`

Each design can contain information such as:

- Unique Design Code
- Design Name
- Interior Category
- Room Type
- Design Description
- Image URL

New designs can be added by inserting additional rows with unique design codes.

The catalogue can support 1,000+ interior designs across multiple categories, depending on the available design data and images.

---

## ☁️ Deployment

The application can be deployed using **Streamlit Community Cloud**.

1. Push the project repository to GitHub.
2. Visit https://share.streamlit.io/
3. Sign in using your GitHub account.
4. Select **New App**.
5. Choose the INTERIOR DECOR repository.
6. Select the main application file (`app.py`).
7. Add the required secrets under Advanced Settings.
8. Click Deploy.

After deployment, the application will be accessible through its Streamlit Cloud URL.

---

## 🔒 Security

- Keep API keys and credentials in Streamlit Secrets.
- Do not commit `secrets.toml` to GitHub.
- Protect admin access with authentication.
- Restrict Google Sheets access to authorized service accounts.
- Keep customer information secure.

---

## 🔮 Future Enhancements

- Advanced interior design filtering.
- More design categories and collections.
- Improved AI-powered design recommendations.
- Enhanced admin analytics and reporting.
- Better customer inquiry tracking.
- Improved mobile responsiveness.

---

## 👨‍💻 Developer

**Abhishek Akhand**

B.Tech – Artificial Intelligence & Data Science



---

## 📜 License

This project is developed for educational and practical application purposes.

---

⭐ If you find this project useful, consider giving the repository a star on GitHub!

**INTERIOR DECOR – Transforming Spaces with Intelligent Design.**
