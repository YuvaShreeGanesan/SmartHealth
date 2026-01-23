const BACKEND_URL = "http://127.0.0.1:8000";

const loginBtn = document.getElementById("loginBtn");
const reminderSection = document.getElementById("reminderSection");
const createBtn = document.getElementById("createBtn");
const logoutBtn = document.getElementById("logoutBtn");
const statusMsg = document.getElementById("statusMsg");

// GET TOKEN FROM URL (AFTER GOOGLE LOGIN)
const params = new URLSearchParams(window.location.search);
const tokenFromUrl = params.get("token");

if (tokenFromUrl) {
  localStorage.setItem("access_token", tokenFromUrl);
  window.history.replaceState({}, document.title, "/frontend/index.html");
}

// CHECK LOGIN STATE
const token = localStorage.getItem("access_token");

if (token) {
  loginBtn.classList.add("hidden");
  reminderSection.classList.remove("hidden");
}

// LOGIN
loginBtn.onclick = () => {
  window.location.href = `${BACKEND_URL}/login/google`;
};

// LOGOUT
logoutBtn.onclick = () => {
  localStorage.clear();
  location.reload();
};

// CREATE REMINDER
createBtn.onclick = async () => {
  const text = document.getElementById("reminderText").value;

  if (!text.trim()) {
    alert("Please enter a reminder");
    return;
  }

  createBtn.disabled = true;
  createBtn.innerText = "Creating...";

  const res = await fetch(
    `${BACKEND_URL}/reminders/ai?text=${encodeURIComponent(text)}`,
    {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${localStorage.getItem("access_token")}`
      }
    }
  );

  if (res.ok) {
    statusMsg.innerText = "✅ Reminder created! You’ll get an email.";
  } else {
    statusMsg.innerText = "❌ Something went wrong";
  }

  createBtn.disabled = false;
  createBtn.innerText = "➕ Create Reminder";
};
