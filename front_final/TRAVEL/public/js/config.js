// config.js
// export const API_Nieym = "http://192.168.2.199:8080";

// export const API_Guojz = "http://192.168.1.199:5000";

export const API_Nieym =
  location.hostname === 'localhost' || location.hostname === '127.0.0.1'
    ? 'http://localhost:8080'
        : 'http://10.29.111.158:8080'; 
    
export const API_Guojz =
  location.hostname === 'localhost' || location.hostname === '127.0.0.1'
    ? 'http://localhost:5000'
    : 'http://10.29.111.158:5000'; 
