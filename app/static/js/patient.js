/* -------------------------------
   Navigation
-------------------------------- */

function goToBook() {
    window.location.href = "/patient/book/";
}

function goBack() {
    window.location.href = "/patient/dashboard/";
}


/* -------------------------------
   Book Appointment
-------------------------------- */

function bookAppointment() {
    const doctor_id = document.getElementById("doctor_id").value;
    const date = document.getElementById("date").value;
    const time = document.getElementById("time").value;

    const errorDiv = document.getElementById("error");
    const successDiv = document.getElementById("success");

    errorDiv.innerText = "";
    successDiv.innerText = "";

    const access = localStorage.getItem("access");

    if (!access) {
        errorDiv.innerText = "Session expired. Please login again.";
        return;
    }

    fetch("/api/patient/book/", {
        method: "POST",
        headers: {
            "Authorization": "Bearer " + access,
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            doctor_id,
            date,
            time
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            errorDiv.innerText = data.error;
        } else {
            successDiv.innerText = data.message;

            // optional auto clear
            setTimeout(() => {
                successDiv.innerText = "";
            }, 3000);
        }
    })
    .catch(() => {
        errorDiv.innerText = "Something went wrong";
    });
}


/* -------------------------------
   Load Patient Notifications
   (Doctor Cancellation Acknowledgement)
-------------------------------- */

function loadNotifications() {
    const access = localStorage.getItem("access");
    if (!access) return;

    fetch("/api/patient/notifications/", {
        headers: {
            "Authorization": "Bearer " + access
        }
    })
    .then(res => res.json())
    .then(notifications => {
        const box = document.getElementById("notifications");
        if (!box) return;

        box.innerHTML = "";

        if (notifications.length === 0) {
            box.innerHTML = "<p>No notifications</p>";
            return;
        }

        notifications.forEach(n => {
            const div = document.createElement("div");
            div.className = "notification";
            div.innerText = n.message;
            box.appendChild(div);

            // 🔔 Popup acknowledgement (optional UX)
            if (!n.is_read) {
                alert("⚠️ " + n.message);
            }
        });
    })
    .catch(() => {
        console.log("Failed to load notifications");
    });
}


/* -------------------------------
   Logout
-------------------------------- */

function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");

    window.location.href = "/login/";
}


/* -------------------------------
   Auto Load on Dashboard
-------------------------------- */

document.addEventListener("DOMContentLoaded", () => {
    loadNotifications();
});
