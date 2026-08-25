import React from "react";

function Sidebar({ activePage, setActivePage }) {
  const menuItems = [
    {
      id: "dashboard",
      label: "Dashboard",
      icon: "🏠",
    },
    {
      id: "upload",
      label: "Upload Report",
      icon: "📄",
    },
    {
      id: "medications",
      label: "Medications",
      icon: "💊",
    },
    {
      id: "reminders",
      label: "Reminders",
      icon: "⏰",
    },
  ];

  const handleLogout = () => {
    localStorage.removeItem("token");
    window.location.href = "/";
  };

  return (
    <aside style={styles.sidebar}>
      <h2 style={styles.logo}>Medical AI</h2>

      <nav>
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActivePage(item.id)}
            style={{
              ...styles.menuButton,
              backgroundColor:
                activePage === item.id ? "#2563eb" : "transparent",
              color: activePage === item.id ? "#ffffff" : "#374151",
            }}
          >
            <span style={styles.icon}>{item.icon}</span>

            {item.label}
          </button>
        ))}
      </nav>

      <button onClick={handleLogout} style={styles.logout}>
        🚪 Logout
      </button>
    </aside>
  );
}

const styles = {
  sidebar: {
    width: "240px",
    minHeight: "100vh",
    backgroundColor: "#ffffff",
    borderRight: "1px solid #e5e7eb",
    padding: "25px 15px",
    boxSizing: "border-box",
    display: "flex",
    flexDirection: "column",
  },

  logo: {
    color: "#1d4ed8",
    marginBottom: "35px",
    paddingLeft: "10px",
  },

  menuButton: {
    width: "100%",
    border: "none",
    padding: "13px 15px",
    marginBottom: "8px",
    borderRadius: "8px",
    textAlign: "left",
    fontSize: "15px",
    cursor: "pointer",
  },

  icon: {
    marginRight: "10px",
  },

  logout: {
    marginTop: "auto",
    width: "100%",
    padding: "12px",
    border: "none",
    borderRadius: "8px",
    backgroundColor: "#fee2e2",
    color: "#dc2626",
    cursor: "pointer",
    fontSize: "15px",
  },
};

export default Sidebar;
