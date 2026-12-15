CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    job_role VARCHAR(255) NOT NULL,
    location VARCHAR(255) DEFAULT '',
    application_date DATE NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Applied',
    job_type VARCHAR(100) DEFAULT '',
    salary VARCHAR(100) DEFAULT '',
    job_link TEXT,
    notes TEXT,
    user_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_applications_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    qualification VARCHAR(255) DEFAULT '',
    college VARCHAR(255) DEFAULT '',
    skills TEXT,
    objective TEXT,
    user_id INT NOT NULL UNIQUE,
    CONSTRAINT fk_profile_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS interviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NULL,
    company_name VARCHAR(255) NOT NULL,
    job_role VARCHAR(255) NOT NULL,
    interview_date DATE NOT NULL,
    interview_time VARCHAR(20) NOT NULL,
    interview_round VARCHAR(100) DEFAULT '',
    interview_type VARCHAR(50) NOT NULL DEFAULT 'Online',
    meeting_link TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'Scheduled',
    feedback TEXT,
    user_id INT NOT NULL,
    CONSTRAINT fk_interviews_application
        FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE SET NULL,
    CONSTRAINT fk_interviews_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reminders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    reminder_date DATE NOT NULL,
    reminder_time VARCHAR(20) NOT NULL,
    reminder_type VARCHAR(50) NOT NULL DEFAULT 'Interview',
    application_id INT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Pending',
    user_id INT NOT NULL,
    CONSTRAINT fk_reminders_application
        FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE SET NULL,
    CONSTRAINT fk_reminders_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
