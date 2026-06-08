const video = document.getElementById("video");
const canvas = document.createElement("canvas");

let markedStudents = new Set(); // prevent duplicates

// Start camera
async function startCamera() {
  const stream = await navigator.mediaDevices.getUserMedia({ video: true });
  video.srcObject = stream;
}

startCamera();

// Add to right sidebar log
function updateAttendance(name, status, time) {
  if (markedStudents.has(name)) return;

  markedStudents.add(name);

  const list = document.getElementById("attendanceList");

  const item = document.createElement("div");
  item.classList.add("attendance-item");

  item.innerHTML = `
    <strong>${name}</strong><br>
    Status: ${status}<br>
    Time: ${time}
  `;

  list.prepend(item);
}

// Send frame to backend
async function detectFace() {
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0);

  const imageData = canvas.toDataURL("image/jpeg");

  try {
    const res = await fetch("http://127.0.0.1:5000/detect", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ image: imageData })
    });

    const data = await res.json();

    document.getElementById("name").innerText = data.name;

    if (data.match) {
      document.getElementById("match").innerText = "Matched";
      document.getElementById("match").className = "match";

      document.getElementById("attendance").innerText = "Marked";
      document.getElementById("status").innerText = "✅ Attendance Marked";

      updateAttendance(data.name, data.status, data.time);

    } else {
      document.getElementById("match").innerText = "No Match";
      document.getElementById("match").className = "no-match";

      document.getElementById("attendance").innerText = "Proxy Detected";
      document.getElementById("status").innerText = "❌ Proxy Detected";

      updateAttendance(data.name, data.status, data.time);
    }

  } catch (err) {
    console.error(err);
  }
}

// Run every 3 sec
setInterval(detectFace, 3000);