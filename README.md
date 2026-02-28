

<body>

<div class="container">

<h1>🎮 Tetriz ft. Multiplayer Game</h1>

<section>
<p>
This is a desktop game developed using <strong>Python</strong> and 
<strong>Pygame</strong>, featuring both <strong>Single Player</strong> 
and <strong>Real-Time Multiplayer</strong> gameplay.
</p>

<p>
The project implements a complete game system including user authentication,
online matchmaking, synchronized multiplayer battles, and persistent
leaderboards. Players can compete individually or challenge another
player through a socket-based server connection.
</p>

<p>
Game data such as accounts and scores are stored using JSON files,
allowing progress and rankings to persist between sessions.
</p>
</section>

<section>
<h2>✨ Features</h2>
<ul>
<li>User Login & Sign-Up System</li>
<li>Single Player Tetris Mode</li>
<li>Online Multiplayer Battle</li>
<li>Lobby & Ready Matchmaking System</li>
<li>Real-Time Game Synchronization</li>
<li>Leaderboard System (Singleplayer & Multiplayer)</li>
<li>Cutesy Background Music and SFX</li>
<li>Animated Loading Screen</li>
<li>Persistent Score Saving</li>
</ul>
</section>

<section>
<h2>🛠 Technologies Used</h2>
<ul>
<li>Python</li>
<li>Pygame</li>
<li>Socket Programming</li>
<li>Multithreading</li>
<li>JSON File Storage</li>
</ul>
</section>

<section>
<h2>⚙️ Requirements</h2>
<p>Make sure the following are installed:</p>
<ul>
<li>Python 3.10+</li>
<li>Pygame</li>
</ul>

<p>Install dependency:</p>
<pre><code>pip install pygame</code></pre>
</section>

<section>
<h2>▶️ How to Run the Project</h2>

<h3>1️⃣ Download the Project</h3>
<p>Clone or download the repository:</p>

<pre><code>git clone &lt;repository-link&gt;</code></pre>

<p>
Or download as ZIP:
<br>
<a href="https://drive.google.com/drive/folders/1628yD6OfRZkhKJrlWPzH70y78qVmEyok?usp=drive_link" target="_blank">
Google Drive Download Link
</a>
</p>

<h3>2️⃣ Start the Server (Required for Multiplayer)</h3>

<pre><code>python server.py</code></pre>

<p>Keep this window running.</p>

<h3>3️⃣ Configure Server IP Address (IMPORTANT)</h3>

<p>Open <strong>multi.py</strong> and locate:</p>

<pre><code>
SERVER_IP = "127.0.0.1"
PORT = 5555
</code></pre>

<p>
Change the IP address to the host computer's IPv4 address.
</p>

<p>Example:</p>

<pre><code>
SERVER_IP = "192.168.1.5"
</code></pre>

<h3>4️⃣ Run the Game Client</h3>

<pre><code>python main.py</code></pre>

<h3>5️⃣ Play</h3>
<ul>
<li>Create or log in to an account</li>
<li>Choose:</li>
<ul>
<li>Single Player</li>
<li>Multiplayer to join the online lobby</li>
</ul>
</ul>

</section>

</div>

</body>
</html>
