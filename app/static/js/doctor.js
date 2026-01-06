document.addEventListener("DOMContentLoaded", loadAppointments);

function loadAppointments() {
    const access = localStorage.getItem("access");

    if (!access) {
        alert("Session expired. Please login again.");
        window.location.href = "/login/";
        return;
    }

    fetch("/api/doctor/appointments/", {
        headers: {
            "Authorization": "Bearer " + access,
            "Content-Type": "application/json"
        }
    })
    .then(res => {
        if (res.status === 401) {
            throw new Error("Unauthorized");
        }
        return res.json();
    })
    .then(data => {
        const tbody = document.getElementById("appointments-body");
        tbody.innerHTML = "";

        if (!Array.isArray(data) || data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="4" style="text-align:center;">
                        No appointments found
                    </td>
                </tr>
            `;
            return;
        }

        data.forEach(a => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${a.patient}</td>
                <td>${a.date}</td>
                <td>${a.time}</td>
                <td>
                    <button onclick="cancelAppointment(${a.id})">
                        Cancel
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    })
    .catch(() => {
        alert("Session expired. Please login again.");
        localStorage.clear();
        window.location.href = "/login/";
    });
}

function cancelAppointment(id) {
    const access = localStorage.getItem("access");

    fetch(`/api/doctor/appointments/${id}/delete/`, {
        method: "DELETE",
        headers: {
            "Authorization": "Bearer " + access
        }
    }).then(() => loadAppointments());
}
function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");

    window.location.href = "/login/";
}
