function register() {
  const username = document.getElementById("username").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value.trim();
  const role = document.getElementById("role").value;

  if (!username || !email || !password || !role) {
    document.getElementById("error").innerText = "All fields are required";
    return;
  }

  fetch("/api/register/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, email, password, role })
  })
  .then(res => res.json())
  .then(data => {
    if (data.error) {
      document.getElementById("error").innerText = data.error;
    } else {
      alert("Registered successfully. Please login.");
      window.location.href = "/";
    }
  });
}

function guestLogin() {
    fetch("/api/guest-login/", {
        method: "POST"
    })
    .then(res => res.json())
    .then(data => {
        localStorage.setItem("access", data.access);
        localStorage.setItem("role", data.role); // "guest"
        window.location.href = "/patient/dashboard/";
    })
    .catch(() => {
        alert("Unable to login as guest");
    });
}

function login() {
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();

  if (!username || !password) {
    document.getElementById("error").innerText = "All fields are required";
    return;
  }

  fetch("/api/login/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  })
  .then(res => res.json())
  .then(data => {
    if (data.error) {
      document.getElementById("error").innerText = data.error;
      return;
    }

    // ✅ store tokens
    localStorage.setItem("access", data.access);
    localStorage.setItem("refresh", data.refresh);
    localStorage.setItem("role", data.role);

    // ✅ redirect
    if (data.role === "doctor") {
      window.location.href = "/doctor/dashboard/";
    } else {
      window.location.href = "/patient/dashboard/";
    }
  })
  .catch(() => {
    document.getElementById("error").innerText = "Login failed";
  });
}
