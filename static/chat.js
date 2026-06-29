const socket = io();

// Username
const username =
    document.body.dataset.username ||
    document.querySelector(".chat-container").dataset.username;

// Elements
const chatBox = document.getElementById("chat-box");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");

const roomForm = document.getElementById("room-form");
const roomInput = document.getElementById("room-name");
const currentRoomText = document.getElementById("current-room");

let currentRoom = "Lobby";


// -----------------------
// Join Lobby
// -----------------------

socket.emit("join", {
    username: username,
    room: currentRoom
});


// -----------------------
// Add Message
// -----------------------

function addMessage(user, msg, time = "") {

    const div = document.createElement("div");

    div.className = "message";

    div.innerHTML = `
        <strong>${user}</strong><br>
        ${msg}
        <br>
        <small>${time}</small>
    `;

    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;
}


// -----------------------
// Add Status
// -----------------------

function addStatus(msg){

    const div = document.createElement("div");

    div.className = "status";

    div.innerHTML = `<center><em>${msg}</em></center>`;

    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;

}


// -----------------------
// Send Message
// -----------------------

messageForm.addEventListener("submit", function(e){

    e.preventDefault();

    const msg = messageInput.value.trim();

    if(msg === "")
        return;

    socket.emit("message",{

        username: username,

        room: currentRoom,

        msg: msg

    });

    messageInput.value="";

});


// -----------------------
// Change Room
// -----------------------

roomForm.addEventListener("submit", function(e){

    e.preventDefault();

    socket.emit("leave",{

        username: username,

        room: currentRoom

    });

    currentRoom = roomInput.value.trim();

    if(currentRoom==="")
        currentRoom="Lobby";

    currentRoomText.innerHTML=currentRoom;

    chatBox.innerHTML="";

    socket.emit("join",{

        username: username,

        room: currentRoom

    });

    roomInput.value="";

});


// -----------------------
// Receive History
// -----------------------

socket.on("history", function(history){

    chatBox.innerHTML="";

    history.forEach(function(item){

        addMessage(
            item.username,
            item.msg,
            item.time
        );

    });

});


// -----------------------
// Receive Message
// -----------------------

socket.on("message", function(data){

    addMessage(

        data.username,

        data.msg,

        data.time

    );

});


// -----------------------
// Receive Status
// -----------------------

socket.on("status", function(data){

    addStatus(data.msg);

});