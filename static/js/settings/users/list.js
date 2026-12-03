"use strict";
// User management settings and modal editor
// This file is part of the settings module. Do not edit directly.

async function renderUserSettings() {
  const mc = document.getElementById("settingsContent");
  const meRes = await fetch("/api/auth/me/");
  const me = await meRes.json();
  const canManage = !!me.user?.is_sysadmin;

  if (!canManage) {
    mc.innerHTML = `<div class="p-4" data-i18n="no_permission_users">You do not have permission to manage users.</div>`;
    applyTranslations();
    return;
  }
  await loadUsers({ page: 1, pageSize: 10, q: "" });
}

async function loadUsers({ page = 1, pageSize = 10, q = "" } = {}) {
  const container = document.getElementById("settingsContent");
  if (!container) {
    return;
  }

  const requestId = ++usersLoadRequestId;

  container.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
            <div style="display:flex;gap:8px;align-items:center">
                <button class="btn-secondary-custom" onclick="toggleSelectAll()" data-i18n="btn_toggle_select">Toggle Select</button>
                <select id="bulkActionSelect" class="form-select" style="width:220px">
                    <option value=""             data-i18n="bulk_actions">Bulk actions</option>
                    <option value="activate"     data-i18n="activate_selected">Activate selected</option>
                    <option value="deactivate"   data-i18n="deactivate_selected">Deactivate selected</option>
                    <option value="delete"       data-i18n="delete_selected">Delete selected</option>
                    <option value="restore"      data-i18n="restore_selected">Restore selected</option>
                    <option value="set_staff_true"  data-i18n="set_staff">Set staff</option>
                    <option value="set_staff_false" data-i18n="unset_staff">Unset staff</option>
                    <option value="set_sysadmin_true"  data-i18n="set_sysadmin">Set sysadmin</option>
                    <option value="set_sysadmin_false" data-i18n="unset_sysadmin">Unset sysadmin</option>
                </select>
                <button class="btn-primary-custom" onclick="applyBulkAction()" data-i18n="btn_apply">Apply</button>
            </div>
            <div style="display:flex;gap:8px">
                <input id="userSearch" class="form-control"
                    data-i18n-placeholder="search_placeholder" value="${q}"
                    style="width:260px" placeholder="Search...">
                <button class="btn-primary-custom" onclick="handleUserSearch()" data-i18n="btn_search">Search</button>
                <button class="btn-primary-custom" onclick="showUserModal(null)" data-i18n="btn_add_user">
                    <i class="bi bi-plus-lg"></i>
                </button>
            </div>
        </div>
        <div style="background:var(--bg-secondary);border:1px solid var(--border-color);
                    border-radius:12px;overflow:visible">
            <div class="table-container">
            <table class="data-table">
                <thead><tr>
                    <th></th>
                    <th data-i18n="user_username">Username</th>
                    <th data-i18n="user_email">Email</th>
                    <th data-i18n="auth_email_verified_label">Email Verified</th>
                    <th data-i18n="auth_account_status_label">Account Status</th>
                    <th data-i18n="user_is_active">Active</th>
                    <th data-i18n="user_roles">Roles</th>
                    <th data-i18n="actions">Actions</th>
                </tr></thead>
                <tbody id="usersTableBody"></tbody>
            </table>
            </div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px">
            <div id="usersPager"></div>
            <select id="usersPageSize" class="form-select" style="width:80px">
                <option>5</option><option selected>10</option><option>25</option><option>50</option>
            </select>
        </div>`;

  const pageSizeEl = document.getElementById("usersPageSize");
  if (pageSizeEl) {
    pageSizeEl.value = pageSize;
  }

  const resp = await fetch(
    `/api/users/?page=${page}&page_size=${pageSize}&q=${encodeURIComponent(q)}`
  );
  const data = await resp.json();

  if (requestId !== usersLoadRequestId) {
    return;
  }

  const usersTableBody = document.getElementById("usersTableBody");
  if (!usersTableBody) {
    return;
  }

  const statusKeyForUser = (user) => {
    const status = String(user.account_status || "active");
    if (status === "pending_email_verification") return "auth_status_verify_email";
    if (status === "rejected") return "auth_status_rejected";
    if (status === "disabled") return "auth_status_disabled";
    if (status === "pending_deletion") return "user_status_pending_deletion";
    return "auth_status_active_label";
  };

  usersTableBody.innerHTML = (data.users || [])
    .map(
      (u) => `
        <tr>
            <td><input type="checkbox" class="user-select" data-id="${u.id}"></td>
            <td>${wfEsc(u.username)}</td>
            <td>${wfEsc(u.email || "—")}</td>
            <td data-i18n="${u.email_verified ? "yes" : "no"}">${u.email_verified ? t("yes", "Yes") : t("no", "No")}</td>
            <td data-i18n="${statusKeyForUser(u)}">${t(statusKeyForUser(u), u.account_status || "active")}</td>
            <td data-i18n="${u.is_active ? "active" : "inactive"}">${u.is_active ? t("active", "Active") : t("inactive", "Inactive")}</td>
            <td>
                ${
                  u.is_sysadmin
                    ? '<span class="badge-sysadmin" data-i18n="user_is_sysadmin">Sysadmin</span> '
                    : u.is_staff
                      ? '<span class="badge-staff" data-i18n="user_is_staff">Staff</span> '
                      : ""
                }
                ${(u.roles || []).map((r) => `<span class="badge-role">${r}</span>`).join(" ")}
                ${!u.is_sysadmin && !u.is_staff && !(u.roles || []).length ? `<span class="text-muted" data-i18n="access_level_normal">${t("access_level_normal", "Normal User")}</span>` : ""}
            </td>
            <td>
                <button class="btn-icon" onclick="showUserModal(${u.id})"><i class="bi bi-pencil"></i></button>
                <button class="btn-icon" onclick="showPermissionsModal(${u.id})"><i class="bi bi-shield-lock"></i></button>
                ${
                  u.deletion_requested_at
                    ? `<small class="text-muted" data-user-purge-at="${u.id}">${t("user_purge_on", "Purged on {date}").replace("{date}", String(u.purge_at || "").slice(0, 10))}</small>
                <button class="btn-icon" data-user-restore="${u.id}" title="${t("user_restore_btn", "Restore")}" onclick="restoreUser(${u.id})"><i class="bi bi-arrow-counterclockwise"></i></button>
                <button class="btn-icon del" data-user-purge="${u.id}" title="${t("user_purge_now_btn", "Delete permanently now")}" onclick="purgeUserNow(${u.id})"><i class="bi bi-x-octagon"></i></button>`
                    : `<button class="btn-icon del" data-user-delete="${u.id}" onclick="deleteUser(${u.id})"><i class="bi bi-trash"></i></button>`
                }
            </td>
        </tr>`
    )
    .join("");

  applyTranslations();
}

async function showUserModal(userId) {
  let u = null;
  if (userId) {
    const res = await fetch(`/api/users/${userId}/`);
    u = (await res.json()).user;
  }
  showModal(`
        <div class="modal-header">
            <h5 class="modal-title" data-i18n="${userId ? "edit_user" : "add_user"}">${userId ? "Edit User" : "Add User"}</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
            <div class="row g-3">
                <div class="col-12">
                    <label data-i18n="user_username">Username</label>
                    <input class="form-control" id="uName" value="${wfEsc(u?.username || "")}" ${u ? "disabled" : ""}>
                </div>
                <div class="col-12">
                    <label data-i18n="user_email">Email</label>
                    <input class="form-control" id="uEmail" value="${wfEsc(u?.email || "")}">
                </div>
                <div class="col-12">
                    <label data-i18n="user_password">Password</label>
                    <input type="password" class="form-control" id="uPassword">
                </div>
                <div class="col-6">
                    <label data-i18n="user_is_active">Active</label>
                    <select class="form-select" id="uActive">
                        <option value="true"  ${!u || u.is_active ? "selected" : ""} data-i18n="yes">Yes</option>
                        <option value="false" ${u && !u.is_active ? "selected" : ""} data-i18n="no">No</option>
                    </select>
                </div>
                <div class="col-6">
                    <label data-i18n="user_access_level">Access Level</label>
                    <select class="form-select" id="uAccessLevel">
                        <option value="normal"   ${!u?.is_staff && !u?.is_sysadmin ? "selected" : ""} data-i18n="access_level_normal">Normal User</option>
                        <option value="staff"    ${u?.is_staff && !u?.is_sysadmin ? "selected" : ""} data-i18n="access_level_staff">Staff User</option>
                        <option value="sysadmin" ${u?.is_sysadmin ? "selected" : ""} data-i18n="access_level_sysadmin">Sysadmin User</option>
                    </select>
                </div>
            </div>
        </div>
        <div class="modal-footer">
            <button class="btn-secondary-custom" data-bs-dismiss="modal" data-i18n="cancel_button">Cancel</button>
            <button class="btn-primary-custom" onclick="saveUser(${userId})" data-i18n="save_button">Save</button>
        </div>`);
  applyTranslations();
}
