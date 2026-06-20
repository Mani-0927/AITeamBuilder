// HackMatch AI Frontend Application Logic

// --- Dashboard Functions ---
async function loadDashboardData() {
    try {
        // 1. Fetch Analytics
        const analyticsRes = await authFetch("/api/analytics/");
        if (analyticsRes.ok) {
            const stats = await analyticsRes.json();
            document.getElementById("statDevelopers").innerText = stats.total_users;
            document.getElementById("statTeams").innerText = stats.total_teams;
            document.getElementById("statGitScore").innerText = stats.average_github_score;
        }

        // 2. Fetch Profile
        const profileRes = await authFetch("/api/profiles/me");
        if (profileRes.ok) {
            const profile = await profileRes.json();
            
            // Populate form
            document.getElementById("profName").value = profile.full_name || "";
            document.getElementById("profGithub").value = profile.github_username || "";
            document.getElementById("profSkills").value = profile.skills || "";
            document.getElementById("profBio").value = profile.bio || "";
            document.getElementById("profInterests").value = profile.interests || "";
            document.getElementById("profExperience").value = profile.experience_years || 0;
            document.getElementById("profAvailability").value = profile.availability || "Full-time";

            // Render Agent Insights
            const agentRoleBadge = document.getElementById("agentRoleBadge");
            const agentStrengths = document.getElementById("agentStrengths");
            const agentWeaknesses = document.getElementById("agentWeaknesses");
            
            if (profile.current_role) {
                agentRoleBadge.innerHTML = `<span class="badge-secondary-custom px-3 py-2 rounded-3 text-secondary animate-pulse-glow"><i class="fa-solid fa-code-merge me-2"></i>${profile.current_role}</span>`;
            } else {
                agentRoleBadge.innerHTML = `<span class="badge bg-dark border border-secondary text-muted px-3 py-2 rounded-3">Pending Analysis</span>`;
            }

            if (profile.strengths) {
                // Convert bullet markdown list to simple HTML bullets
                agentStrengths.innerHTML = formatMarkdownBullets(profile.strengths, "text-success", "fa-circle-check");
            } else {
                agentStrengths.innerHTML = `<p class="small text-muted italic">No profile analysis available yet. Save changes or analyze GitHub to trigger Profile Analyzer.</p>`;
            }

            if (profile.weaknesses) {
                agentWeaknesses.innerHTML = formatMarkdownBullets(profile.weaknesses, "text-danger", "fa-circle-exclamation");
            } else {
                agentWeaknesses.innerHTML = `<p class="small text-muted italic">No weaknesses analyzed. Complete your profile details.</p>`;
            }

            // Render GitHub Stats
            const git = profile.github_analysis;
            const gitScoreBar = document.getElementById("gitScoreBar");
            const gitScoreLabel = document.getElementById("gitScoreLabel");
            
            if (git) {
                gitScoreLabel.innerText = `${git.score}/100`;
                gitScoreBar.style.width = `${git.score}%`;
                
                // Color bar based on score
                if (git.score >= 80) {
                    gitScoreBar.className = "progress-bar bg-success progress-bar-striped progress-bar-animated";
                } else if (git.score >= 60) {
                    gitScoreBar.className = "progress-bar bg-info progress-bar-striped progress-bar-animated";
                } else {
                    gitScoreBar.className = "progress-bar bg-warning progress-bar-striped";
                }

                document.getElementById("gitRepos").innerText = git.public_repos;
                document.getElementById("gitStars").innerText = git.stars;
                document.getElementById("gitContribs").innerText = git.contributions_estimate;
            } else {
                gitScoreLabel.innerText = `0/100`;
                gitScoreBar.style.width = `0%`;
                document.getElementById("gitRepos").innerText = "0";
                document.getElementById("gitStars").innerText = "0";
                document.getElementById("gitContribs").innerText = "0";
            }
        }
    } catch (err) {
        console.error("Error loading dashboard data:", err);
    }
}

// Simple parser for bullet lists from Gemini
function formatMarkdownBullets(text, colorClass, iconClass) {
    if (!text) return "";
    const lines = text.split("\n");
    let html = `<ul class="list-unstyled mb-0">`;
    lines.forEach(line => {
        const clean = line.replace(/^-\s*/, "").replace(/^\*\s*/, "").trim();
        if (clean) {
            html += `<li class="mb-2 d-flex align-items-start gap-2">
                        <i class="fa-solid ${iconClass} ${colorClass} mt-1" style="font-size: 0.85rem;"></i>
                        <span class="small text-muted">${clean}</span>
                     </li>`;
        }
    });
    html += "</ul>";
    return html;
}

// Handle Profile Form Submission
const profileForm = document.getElementById("profileForm");
if (profileForm) {
    profileForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const profileAlert = document.getElementById("profileAlert");
        
        const payload = {
            full_name: document.getElementById("profName").value,
            github_username: document.getElementById("profGithub").value,
            skills: document.getElementById("profSkills").value,
            bio: document.getElementById("profBio").value,
            interests: document.getElementById("profInterests").value,
            experience_years: parseInt(document.getElementById("profExperience").value) || 0,
            availability: document.getElementById("profAvailability").value
        };

        showProfileAlert("Saving profile adjustments...", "info");

        try {
            const response = await authFetch("/api/profiles/me", {
                method: "PUT",
                body: payload
            });

            if (response.ok) {
                showProfileAlert("Profile saved successfully! Running Profile Analyzer Agent...", "success");
                
                // Immediately trigger GitHub Analyzer in the background if username exists
                if (payload.github_username) {
                    await authFetch("/api/profiles/me/analyze-github", { method: "POST" });
                }
                
                await loadDashboardData();
                showProfileAlert("Profile and agent analysis successfully updated!", "success");
            } else {
                const data = await response.json();
                showProfileAlert(data.detail || "Unable to save profile.", "danger");
            }
        } catch (err) {
            showProfileAlert("Network connectivity error occurred.", "danger");
            console.error(err);
        }
    });
}

function showProfileAlert(msg, type) {
    const alertEl = document.getElementById("profileAlert");
    if (!alertEl) return;
    if (!msg) {
        alertEl.classList.add("d-none");
        return;
    }
    alertEl.innerText = msg;
    alertEl.className = `alert py-2 px-3 small rounded-3 mb-3 alert-${type}`;
    alertEl.classList.remove("d-none");
}

// On-demand GitHub sync
const btnSyncGithub = document.getElementById("btnSyncGithub");
if (btnSyncGithub) {
    btnSyncGithub.addEventListener("click", async () => {
        const syncStatus = document.getElementById("profileSyncStatus");
        const githubUsername = document.getElementById("profGithub").value.trim();
        
        if (!githubUsername) {
            showProfileAlert("GitHub analysis requires a username to run.", "warning");
            return;
        }

        syncStatus.innerText = "Sync status: analyzing GitHub...";
        showProfileAlert("GitHub Analyzer Agent scanning repositories...", "info");
        btnSyncGithub.disabled = true;

        try {
            const response = await authFetch("/api/profiles/me/analyze-github", {
                method: "POST"
            });

            if (response.ok) {
                await loadDashboardData();
                syncStatus.innerText = "Sync status: complete";
                showProfileAlert("GitHub Analyzer Agent analysis complete!", "success");
            } else {
                const data = await response.json();
                syncStatus.innerText = "Sync status: failed";
                showProfileAlert(data.detail || "Sync failed.", "danger");
            }
        } catch (err) {
            syncStatus.innerText = "Sync status: network error";
            showProfileAlert("Network request failed.", "danger");
        } finally {
            btnSyncGithub.disabled = false;
        }
    });
}


// --- Teams & Live Log Stream Functions ---
async function loadTeamsData() {
    try {
        const response = await authFetch("/api/teams/");
        if (!response.ok) return;
        
        const teams = await response.json();
        const container = document.getElementById("teamsContainer");
        const countBadge = document.getElementById("teamsCountBadge");
        
        if (!container) return;
        
        countBadge.innerText = `${teams.length} Teams formed`;
        
        if (teams.length === 0) {
            container.innerHTML = `
                <div class="glass-panel p-5 text-center text-muted" id="noTeamsPlaceholder">
                    <i class="fa-solid fa-users-slash fa-3x mb-3 text-secondary"></i>
                    <h5>No Hackathon Teams Formed Yet</h5>
                    <p class="small mb-0">Use the control panel on the left to initiate the Multi-Agent team matching engine.</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = ""; // Clear placeholder
        
        teams.forEach((team, tIdx) => {
            const prediction = team.success_prediction;
            const probability = prediction ? prediction.probability : 70.0;
            const rationale = prediction ? prediction.rationale : "Baseline team estimation details pending.";
            
            // Format Conflicts
            let conflictsHtml = `<p class="small text-success mb-0"><i class="fa-solid fa-circle-check"></i> No critical conflicts detected. Excellent chemistry.</p>`;
            if (team.conflict_reports && team.conflict_reports.length > 0) {
                conflictsHtml = `<div class="d-flex flex-column gap-2">`;
                team.conflict_reports.forEach(conf => {
                    let alertClass = "badge-alert";
                    let icon = "fa-triangle-exclamation";
                    
                    if (conf.severity === "Medium") {
                        alertClass = "bg-warning bg-opacity-10 text-warning border-warning border border-opacity-25";
                        icon = "fa-circle-exclamation";
                    } else if (conf.severity === "Low") {
                        alertClass = "bg-info bg-opacity-10 text-info border-info border border-opacity-25";
                        icon = "fa-circle-info";
                    }
                    
                    conflictsHtml += `
                        <div class="p-2 rounded-3 small ${alertClass} d-flex align-items-start gap-2">
                            <i class="fa-solid ${icon} mt-1"></i>
                            <div>
                                <strong class="text-uppercase" style="font-size:0.75rem">${conf.conflict_type} (${conf.severity})</strong>:
                                <div class="mt-0.5" style="opacity: 0.9">${conf.description}</div>
                            </div>
                        </div>
                    `;
                });
                conflictsHtml += `</div>`;
            }

            // Format Project Recommendations
            let projectsHtml = "";
            team.project_recommendations.forEach((p, pIdx) => {
                projectsHtml += `
                    <div class="col-md-4">
                        <div class="p-3 bg-dark bg-opacity-25 border border-secondary border-opacity-25 rounded-3 h-100 d-flex flex-column justify-content-between">
                            <div>
                                <h5 class="h6 text-white fw-bold mb-1"><i class="fa-solid fa-lightbulb text-warning me-1"></i> ${p.title}</h5>
                                <p class="text-muted mb-3" style="font-size:0.8rem; line-height: 1.4">${p.description}</p>
                            </div>
                            <div class="small text-primary border-top pt-2 mt-auto" style="font-size:0.75rem">
                                <strong>Stack:</strong> ${p.suggested_tech_stack}
                            </div>
                        </div>
                    </div>
                `;
            });

            // Format Members & Roles
            let membersHtml = "";
            
            // Build lookup of roles title and tasks
            const roleLookup = {};
            team.roles.forEach(r => {
                roleLookup[r.profile_id] = { title: r.title, tasks: r.tasks };
            });

            team.members.forEach(m => {
                const memberProfile = m.profile;
                const roleDetails = roleLookup[memberProfile.id] || { title: m.assigned_role || "Developer", tasks: "Assist on general engineering modules." };
                const githubScore = memberProfile.github_analysis ? memberProfile.github_analysis.score : 50;

                membersHtml += `
                    <div class="member-row">
                        <div class="row align-items-center g-2">
                            <div class="col-md-5">
                                <div class="member-name">${memberProfile.full_name}</div>
                                <div class="member-role">${roleDetails.title}</div>
                            </div>
                            <div class="col-md-3 text-md-center">
                                <span class="badge-custom px-2 py-1" style="font-size:0.75rem">${memberProfile.current_role || "Generalist"}</span>
                                <span class="small text-muted ms-1">${memberProfile.experience_years}y exp</span>
                            </div>
                            <div class="col-md-4">
                                <div class="small text-muted text-md-end">
                                    <i class="fa-brands fa-github text-primary me-1"></i> Git Score: <strong>${githubScore}</strong>
                                </div>
                            </div>
                            <div class="col-12 mt-2 border-top border-secondary border-opacity-10 pt-2">
                                <div class="small text-muted" style="font-size:0.8rem">
                                    <strong class="text-white"><i class="fa-solid fa-list-check me-1 text-secondary"></i> Tasks:</strong> ${roleDetails.tasks}
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            });

            // Compile Explainability Markdown using Marked library
            const explanationHtml = typeof marked !== "undefined" && team.explanation
                ? marked.parse(team.explanation) 
                : `<p class="small text-muted italic">Explainability report not available.</p>`;

            // Render Team Card HTML
            const teamCard = document.createElement("div");
            teamCard.className = "glass-panel team-card glass-panel-hover";
            teamCard.innerHTML = `
                <div class="team-header">
                    <h3 class="team-name"><i class="fa-solid fa-rocket text-secondary me-2"></i>${team.name}</h3>
                    <div class="team-prediction-badge">
                        <span class="small text-muted">Success Prob.</span>
                        <span class="team-prediction-value">${probability}%</span>
                    </div>
                </div>

                <div class="row g-4 mb-4">
                    <!-- Left: Members & Roles -->
                    <div class="col-lg-7">
                        <div class="card-title-sec"><i class="fa-solid fa-id-badge text-primary"></i> Team Roles Allocation</div>
                        ${membersHtml}
                    </div>

                    <!-- Right: Success prediction rationale & Conflicts -->
                    <div class="col-lg-5">
                        <div class="card-title-sec"><i class="fa-solid fa-chart-line text-secondary"></i> Success Prediction Rationale</div>
                        <p class="small text-muted mb-4" style="line-height: 1.5">${rationale}</p>

                        <div class="card-title-sec"><i class="fa-solid fa-shield-halved text-accent"></i> Conflict & Risk Scan</div>
                        ${conflictsHtml}
                    </div>
                </div>

                <!-- Projects Recommendations Row -->
                <div class="mb-4">
                    <div class="card-title-sec"><i class="fa-solid fa-diagram-project text-primary"></i> Customized Project Ideas</div>
                    <div class="row g-3">
                        ${projectsHtml}
                    </div>
                </div>

                <!-- Explainability Report Accordion -->
                <div class="accordion border border-secondary border-opacity-25 rounded-3 bg-dark bg-opacity-25" id="accordion_${team.id}">
                    <div class="accordion-item bg-transparent border-0">
                        <h2 class="accordion-header bg-transparent" id="heading_${team.id}">
                            <button class="accordion-button bg-transparent collapsed text-white fw-bold shadow-none small py-2.5" type="button" data-bs-toggle="collapse" data-bs-target="#collapse_${team.id}">
                                <i class="fa-solid fa-circle-info text-primary me-2"></i> View AI Decision Trace & Explainability Report
                            </button>
                        </h2>
                        <div id="collapse_${team.id}" class="accordion-collapse collapse" data-bs-parent="#accordion_${team.id}">
                            <div class="accordion-body border-top border-secondary border-opacity-25 text-muted small py-3" style="line-height: 1.6">
                                ${explanationHtml}
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            container.appendChild(teamCard);
        });

    } catch (err) {
        console.error("Error loading formed teams:", err);
    }
}

// Generate Teams Stream Handler
const btnGenerateTeams = document.getElementById("btnGenerateTeams");
if (btnGenerateTeams) {
    btnGenerateTeams.addEventListener("click", () => {
        const teamSizeSelect = document.getElementById("teamSizeSelect");
        const teamSize = teamSizeSelect.value;
        const themeInput = document.getElementById("themeInput");
        const theme = themeInput ? themeInput.value.trim() : "";
        const consoleEl = document.getElementById("agentConsole");
        
        if (!consoleEl) return;
        
        // Setup initial UI states
        consoleEl.innerHTML = `<div class="log-entry text-muted">[System] Contacting backend agent pipeline...</div>`;
        btnGenerateTeams.disabled = true;
        btnGenerateTeams.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span> Orchestrating...`;

        // Check if token exists
        const token = getToken();
        if (!token) {
            logout();
            return;
        }
        
        triggerFetchStreaming(teamSize, theme, consoleEl);
    });
}

// Fetch body stream parser to get real-time lines with Authorization headers
async function triggerFetchStreaming(teamSize, theme, consoleEl) {
    try {
        const response = await authFetch(`/api/teams/generate-stream?team_size=${teamSize}&theme=${encodeURIComponent(theme)}`);
        
        if (!response.ok) {
            consoleEl.innerHTML += `<div class="log-entry text-danger">❌ Generation API failed: ${response.statusText}</div>`;
            resetGenerateButton();
            return;
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n\n");
            
            // Retain the last unfinished line in buffer
            buffer = lines.pop();
            
            for (const line of lines) {
                if (line.trim().startsWith("data:")) {
                    const logMsg = line.replace("data:", "").trim();
                    if (logMsg === "[DONE]") {
                        appendConsoleLog(consoleEl, "🏁 Multi-agent pipeline finished execution. Rendering dashboard teams view.", "text-success");
                        setTimeout(() => {
                            loadTeamsData();
                            resetGenerateButton();
                        }, 1000);
                        return;
                    }
                    
                    // Style matching
                    let color = "";
                    if (logMsg.includes("🚀") || logMsg.includes("🏁")) {
                        color = "text-white fw-bold";
                    } else if (logMsg.includes("❌")) {
                        color = "text-danger";
                    } else if (logMsg.includes("⚠️")) {
                        color = "text-warning";
                    } else if (logMsg.includes("✅")) {
                        color = "text-success";
                    } else if (logMsg.includes("[GitHub Analyzer")) {
                        color = "text-info";
                    } else if (logMsg.includes("[Profile Analyzer")) {
                        color = "text-warning";
                    } else if (logMsg.includes("[Skill Classification")) {
                        color = "text-primary";
                    } else if (logMsg.includes("[Team Formation")) {
                        color = "text-white";
                    } else if (logMsg.includes("[Conflict Detection")) {
                        color = "text-accent";
                    } else if (logMsg.includes("[Success Prediction") || logMsg.includes("[Role Assignment") || logMsg.includes("[Project Recommendation") || logMsg.includes("[Explainability")) {
                        color = "text-muted";
                    }
                    
                    appendConsoleLog(consoleEl, logMsg, color);
                }
            }
        }
    } catch (err) {
        appendConsoleLog(consoleEl, `❌ Connection error during orchestration: ${err.message}`, "text-danger");
        resetGenerateButton();
    }
}

function appendConsoleLog(consoleEl, text, colorClass = "") {
    const entry = document.createElement("div");
    entry.className = `log-entry ${colorClass}`;
    entry.innerText = text;
    consoleEl.appendChild(entry);
    consoleEl.scrollTop = consoleEl.scrollHeight;
}

function resetGenerateButton() {
    const btn = document.getElementById("btnGenerateTeams");
    if (!btn) return;
    btn.disabled = false;
    btn.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles me-2"></i> Form Hackathon Teams`;
}

// Reset / Clear Teams Handler
const btnClearTeams = document.getElementById("btnClearTeams");
if (btnClearTeams) {
    btnClearTeams.addEventListener("click", async () => {
        const consoleEl = document.getElementById("agentConsole");
        if (confirm("Are you sure you want to clear the entire team board? This will delete all generated teams.")) {
            try {
                if (consoleEl) consoleEl.innerHTML = `<div class="log-entry text-muted">[System] Contacting database to clear teams...</div>`;
                const response = await authFetch("/api/teams/clear", { method: "POST" });
                if (response.ok) {
                    if (consoleEl) appendConsoleLog(consoleEl, "✅ Database successfully cleared. Returning board to initial state.", "text-success");
                    loadTeamsData();
                } else {
                    const data = await response.json();
                    if (consoleEl) appendConsoleLog(consoleEl, `❌ Failed to clear teams: ${data.detail}`, "text-danger");
                }
            } catch (err) {
                if (consoleEl) appendConsoleLog(consoleEl, `❌ Network request failed: ${err.message}`, "text-danger");
            }
        }
    });
}
