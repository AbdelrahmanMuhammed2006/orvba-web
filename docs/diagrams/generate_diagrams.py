import html
import os
import textwrap
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont


ROOT = os.path.dirname(__file__)
EXPORTS = os.path.join(ROOT, "exports")
SCALE = 2
PALETTE = {
    "blue": ("#245B91", "#EAF2FA"),
    "teal": ("#168A8A", "#E7F5F3"),
    "purple": ("#7865A5", "#F0ECFA"),
    "amber": ("#C88816", "#FFF5DF"),
    "gray": ("#5C6B7A", "#F2F4F7"),
    "red": ("#B94949", "#FCECEC"),
}
INK = "#1F2937"
MUTED = "#536477"
LINE = "#355E88"
LIGHT_LINE = "#AAB8C8"
WHITE = "#FFFFFF"


def node(key, x, y, w, h, title="", body="", color="blue", kind="card"):
    return {
        "id": key, "x": x, "y": y, "w": w, "h": h,
        "title": title, "body": body, "color": color, "kind": kind,
    }


def edge(key, source=None, target=None, src=(0.5, 0.5), dst=(0.5, 0.5),
         via=None, start=None, end=None, arrow=True, dashed=False, color=LINE,
         width=2, arrow_style="block"):
    return {
        "id": key, "source": source, "target": target, "src": src, "dst": dst,
        "via": via or [], "start": start, "end": end, "arrow": arrow,
        "dashed": dashed, "color": color, "width": width,
        "arrow_style": arrow_style,
    }


def label(key, x, y, text, w=150, h=34):
    return node(key, x, y, w, h, body=text, color="gray", kind="label")


def card(key, x, y, w, h, title, body, color="blue"):
    return node(key, x, y, w, h, title, body, color, "card")


def p(name, width, height, subtitle, nodes, edges):
    return {"name": name, "width": width, "height": height,
            "subtitle": subtitle, "nodes": nodes, "edges": edges}


architecture = p(
    "ORVBA | Application Architecture", 1700, 1000,
    "Layered client-server design. Arrows show implemented calls/events; the deployment note is configuration, not a live service.",
    [
        card("roles", 70, 300, 230, 200, "ACTORS",
             "Vehicle owner\nMechanic\nAdministrator", "amber"),
        card("client", 370, 245, 330, 230, "REACT SPA",
             "Role portals + split workspace\nProtected client routes\nSearch, forms, charts, chat\nPagination + session context", "blue"),
        card("api", 800, 245, 350, 240, "EXPRESS + SOCKET.IO",
             "Versioned /api/v1 REST\nJWT role middleware\nHelmet, exact CORS, rate limits\nSanitization + error handling", "teal"),
        card("services", 800, 590, 350, 220, "APPLICATION LOGIC",
             "Controllers + Mongoose\nMechanic matching + dispatch\nChat, invoice/payment records\nBackground expiry + events", "purple"),
        card("mongo", 1270, 265, 330, 200, "MONGODB",
             "11 Mongoose models\n23 declared indexes + _id indexes\nAtlas connection verified by health\nLive inventory not exposed", "amber"),
        card("deployment", 1270, 585, 330, 230, "DEPLOYMENT STATUS",
             "Render Docker service configured\nHTTPS health verified\nDatabase reports connected\nUploads use ephemeral local disk", "gray"),
        label("rest-label", 700, 330, "REST", 75),
        label("calls-label", 915, 500, "route/controller calls", 170),
        label("mongo-label", 1145, 690, "Mongoose", 110),
        label("events-label", 660, 165, "Socket.IO + authenticated SSE", 250),
    ],
    [
        edge("roles-client", "roles", "client", (1, .5), (0, .5),
             [(330, 400), (330, 360)]),
        edge("client-api", "client", "api", (1, .48), (0, .42)),
        edge("api-services", "api", "services", (.5, 1), (.5, 0)),
        edge("services-db", "services", "mongo", (1, .48), (0, .68),
             [(1210, 696), (1210, 401)]),
        edge("api-client-events", "api", "client", (.5, 0), (.5, 0),
             [(975, 190), (535, 190)], color="#7865A5"),
    ],
)


erd_core = p(
    "ORVBA | Core Request Data Model", 1700, 1190,
    "Solid arrows correspond to explicit Mongoose refs. Cardinality labels read source to target; these are document references, not SQL foreign keys.",
    [
        card("user", 80, 190, 300, 180, "USER",
             "Unique email + phone\nProfile, vehicle details\nPassword/reset fields", "blue"),
        card("mechanic", 700, 190, 300, 180, "MECHANIC",
             "Unique email + phone\nApproval + availability\ncategories[] references", "teal"),
        card("category", 1320, 190, 300, 180, "SERVICE CATEGORY",
             "Unique name + slug\nActive flag + estimate", "amber"),
        card("request", 690, 520, 400, 220, "REQUEST",
             "Required userId; optional mechanicId/categoryId\nDirect or broadcast; status + urgency\nLocation, coordinates, radius, expiry\nIndexes for dispatch and history", "purple"),
        card("message", 60, 900, 300, 160, "MESSAGE",
             "Required requestId ref\nsenderId + role (not a ref)\nBody limited to 1,000 chars", "blue"),
        card("attachment", 450, 900, 320, 160, "ATTACHMENT",
             "Optional requestId ref\nUploader ID + role (not a ref)\nImage metadata + URL", "blue"),
        card("payment", 1000, 900, 360, 180, "PAYMENT",
             "Unique required requestId ref\nAlso required userId + mechanicId refs\nAmount + payment state\nNo processor integration", "amber"),
        label("mech-category-label", 1030, 220, "0..* ↔ 0..* categories[]", 220),
        label("user-request-label", 430, 250, "1 user → 0..* requests", 190),
        label("mechanic-request-label", 820, 420, "1 mechanic → 0..* requests", 230),
        label("category-request-label", 1100, 390, "1 category → 0..* requests", 220),
        label("request-message-label", 390, 790, "1 request → 0..* messages", 220),
        label("request-attachment-label", 585, 810, "1 request → 0..* attachments", 245),
        label("request-payment-label", 1030, 800, "1 request → 0..1 payment", 210),
    ],
    [
        edge("user-request", "user", "request", (1, .5), (0, .3),
             [(520, 280), (520, 586)]),
        edge("mechanic-request", "mechanic", "request", (.5, 1), (.5, 0),
             [(850, 430), (890, 430)]),
        edge("category-request", "category", "request", (0, .5), (1, .3),
             [(1180, 280), (1180, 586)]),
        edge("mechanic-category", "mechanic", "category", (1, .25), (0, .25)),
        edge("request-message", "request", "message", (0, .65), (1, .5),
             [(520, 663), (520, 830), (360, 830)]),
        edge("request-attachment", "request", "attachment", (.25, 1), (.5, 0),
             [(790, 820), (610, 820)]),
        edge("request-payment", "request", "payment", (.78, 1), (.5, 0),
             [(1002, 820), (1180, 820)]),
    ],
)


billing = p(
    "ORVBA | Payment References", 1600, 930,
    "A focused relationship view of Payment.js. Each payment requires exactly one user, mechanic, and request reference.",
    [
        card("bill-user", 100, 230, 320, 180, "USER",
             "Payment.userId → User\nA user may have many payment records", "blue"),
        card("bill-request", 640, 230, 320, 180, "REQUEST",
             "Payment.requestId → Request\nUnique index: at most one payment per request", "purple"),
        card("bill-mechanic", 1180, 230, 320, 180, "MECHANIC",
             "Payment.mechanicId → Mechanic\nA mechanic may have many payment records", "teal"),
        card("bill-payment", 640, 620, 320, 190, "PAYMENT",
             "Required refs: requestId, userId, mechanicId\nUnique requestId; amount ≥ 1\nStatus: Pending / Paid / Refunded\nState record only; no gateway", "amber"),
        label("bill-user-label", 185, 515, "1 user → 0..* payments", 205),
        label("bill-request-label", 700, 500, "1 request → 0..1 payment", 210),
        label("bill-mechanic-label", 1210, 515, "1 mechanic → 0..* payments", 235),
    ],
    [
        edge("bill-user-edge", "bill-user", "bill-payment", (.5, 1), (0, .5),
             [(260, 530), (600, 530)]),
        edge("bill-request-edge", "bill-request", "bill-payment", (.5, 1), (.5, 0)),
        edge("bill-mechanic-edge", "bill-mechanic", "bill-payment", (.5, 1), (1, .5),
             [(1340, 530), (1000, 530)]),
    ],
)


supporting = p(
    "ORVBA | Supporting Collections", 1600, 960,
    "Standalone collections and role-scoped identifiers. No account-reference line is drawn where the Mongoose schema has no ref.",
    [
        card("admin", 100, 200, 320, 190, "ADMIN",
             "Unique username\nPassword hash + display name\nSeparate role collection", "amber"),
        card("feedback", 640, 200, 320, 190, "FEEDBACK",
             "senderId + senderRole\nNo Mongoose ref to User/Mechanic\nCategory + message", "teal"),
        card("refresh", 100, 530, 420, 220, "REFRESH TOKEN",
             "subjectId + role (no Mongoose ref)\nOnly token hash stored\nRotation, expiry + revocation\nTTL index on expiresAt", "gray"),
        card("joblog", 830, 530, 420, 220, "JOB LOG",
             "Job type + outcome + run time\nProcessed count + summary/payload\nNo account owner field", "gray"),
        node("reference-note", 600, 790, 850, 105,
             "REFERENCE RULE", "Role-scoped IDs: Feedback.senderId, RefreshToken.subjectId,\nMessage.senderId, and Attachment.uploadedById have no Mongoose ref.", "amber", "note"),
    ],
    [],
)


workflow = p(
    "ORVBA | Activity: Request and First Acceptance", 1800, 1640,
    "UML activity notation: filled initial node, action nodes, decision diamonds, guarded branches, directional control flow, and final node.",
    [
        node("start", 850, 150, 44, 44, kind="start"),
        node("submit", 690, 250, 365, 110, "OWNER ACTION",
             "Enter issue, location, category,\nurgency, radius, and optional photo", "blue", "action"),
        node("persist", 690, 420, 365, 110, "SYSTEM ACTION",
             "Validate request and persist\nstatus = Pending", "teal", "action"),
        node("mode", 790, 585, 165, 130, "Request\nmode?", kind="diamond"),
        node("direct", 250, 780, 365, 110, "DIRECT PATH",
             "Link request to the\nowner-selected mechanic", "amber", "action"),
        node("broadcast", 1120, 780, 390, 110, "BROADCAST PATH",
             "Match available mechanics;\nsend eligible request offer", "purple", "action"),
        node("accept", 1120, 955, 390, 110, "MECHANIC ACTION",
             "Mechanic accepts the broadcast offer", "blue", "action"),
        node("atomic", 1120, 1120, 390, 110, "DATABASE ACTION",
             "Conditional update claims only\nif request is still Pending", "teal", "action"),
        node("claimed", 1540, 1115, 150, 125, "Claim\nwon?", kind="diamond"),
        node("assigned", 610, 1320, 420, 115, "ASSIGNED REQUEST",
             "Continue status updates, chat,\ninvoice record, and owner feedback", "blue", "action"),
        node("conflict", 1325, 1320, 360, 110, "COMPETING ACCEPT",
             "Return HTTP 409; another mechanic\nalready claimed the request", "red", "action"),
        node("complete", 800, 1515, 48, 48, kind="final"),
        label("direct-guard", 610, 635, "[direct]", 100),
        label("broadcast-guard", 980, 635, "[broadcast]", 130),
        label("notify-label", 1240, 915, "eligible offer", 140),
        label("accept-label", 1240, 1075, "accept request", 140),
        label("won-guard", 1200, 1238, "[claimed]", 110),
        label("lost-guard", 1510, 1250, "[already claimed]", 165),
    ],
    [
        edge("start-submit", "start", "submit", (.5, 1), (.5, 0)),
        edge("submit-persist", "submit", "persist", (.5, 1), (.5, 0)),
        edge("persist-mode", "persist", "mode", (.5, 1), (.5, 0)),
        edge("mode-direct", "mode", "direct", (0, .55), (1, .5),
             [(630, 655), (630, 835)]),
        edge("mode-broadcast", "mode", "broadcast", (1, .55), (0, .5),
             [(1120, 655), (1120, 835)]),
        edge("broadcast-accept", "broadcast", "accept", (.5, 1), (.5, 0)),
        edge("accept-atomic", "accept", "atomic", (.5, 1), (.5, 0)),
        edge("atomic-claimed", "atomic", "claimed", (1, .5), (0, .5)),
        edge("direct-assigned", "direct", "assigned", (1, .5), (0, .5),
             [(640, 835), (640, 1377)]),
        edge("won-assigned", "claimed", "assigned", (0, .78), (1, .5),
             [(1540, 1255), (1080, 1255), (1080, 1377)]),
        edge("lost-conflict", "claimed", "conflict", (.5, 1), (.5, 0),
             [(1615, 1270), (1505, 1270)]),
        edge("assigned-complete", "assigned", "complete", (.5, 1), (.5, 0)),
    ],
)


use_cases = p(
    "ORVBA | Role Use Cases", 1700, 1120,
    "Use cases state actor goals inside the system boundary. Association lines are intentionally unlabelled and have no direction arrow.",
    [
        node("system-boundary", 330, 155, 1290, 850,
             "ORVBA WEB APPLICATION", "", "gray", "boundary"),
        node("owner-actor", 75, 265, 145, 130, "Vehicle owner", kind="actor"),
        node("mechanic-actor", 75, 525, 145, 130, "Mechanic", kind="actor"),
        node("admin-actor", 75, 785, 145, 130, "Administrator", kind="actor"),
        node("owner-bus", 360, 315, 2, 80, kind="anchor"),
        node("mechanic-bus", 360, 575, 2, 80, kind="anchor"),
        node("admin-bus", 360, 835, 2, 80, kind="anchor"),
        node("uc-owner-request", 465, 250, 360, 125, "Create assistance request",
             "Direct or broadcast; location,\ncategory, urgency, radius", "blue", "ellipse"),
        node("uc-owner-service", 1010, 250, 470, 125, "Follow service and communicate",
             "Status, chat, invoice/payment state,\nfeedback", "blue", "ellipse"),
        node("uc-mechanic-job", 465, 510, 360, 125, "Accept work and update job",
             "Availability, request feed,\nstatus lifecycle", "teal", "ellipse"),
        node("uc-mechanic-chat", 1010, 510, 470, 125, "Chat and submit invoice",
             "Authenticated request conversation\nand invoice record", "teal", "ellipse"),
        node("uc-admin-manage", 465, 770, 360, 125, "Manage mechanics and categories",
             "Approve/block mechanics;\nmaintain service categories", "amber", "ellipse"),
        node("uc-admin-review", 1010, 770, 470, 125, "Review records and analytics",
             "Filters, KPIs/charts, supported\nadministrative jobs", "amber", "ellipse"),
        node("auth-note", 465, 930, 1015, 50, "",
             "Users authenticate; protected routes are also enforced by backend role middleware.", "gray", "label"),
    ],
    [
        edge("owner-request-link", "owner-actor", "uc-owner-request", (1, .5), (0, .5),
             [(360, 330), (360, 312)], arrow=False),
        edge("owner-service-link", "owner-actor", "uc-owner-service", (1, .5), (0, .5),
             [(360, 330), (360, 430), (980, 430), (980, 312)], arrow=False),
        edge("mechanic-job-link", "mechanic-actor", "uc-mechanic-job", (1, .5), (0, .5),
             [(360, 590), (360, 572)], arrow=False),
        edge("mechanic-chat-link", "mechanic-actor", "uc-mechanic-chat", (1, .5), (0, .5),
             [(360, 590), (360, 680), (980, 680), (980, 572)], arrow=False),
        edge("admin-manage-link", "admin-actor", "uc-admin-manage", (1, .5), (0, .5),
             [(360, 850), (360, 832)], arrow=False),
        edge("admin-review-link", "admin-actor", "uc-admin-review", (1, .5), (0, .5),
             [(360, 850), (360, 750), (980, 750), (980, 832)], arrow=False),
    ],
)


sequence_nodes = [
    node("lifeline-owner", 100, 155, 170, 95, "OWNER", "", "blue", "participant"),
    node("lifeline-client", 390, 155, 190, 95, "REACT CLIENT", "", "blue", "participant"),
    node("lifeline-api", 690, 155, 190, 95, "EXPRESS API", "", "teal", "participant"),
    node("lifeline-db", 1000, 155, 190, 95, "MONGODB", "", "amber", "participant"),
    node("lifeline-mechanic", 1300, 155, 190, 95, "MECHANIC", "", "purple", "participant"),
    node("api-active", 774, 370, 12, 585, kind="activation"),
    node("db-active", 1084, 455, 12, 370, kind="activation"),
    node("mech-active", 1384, 610, 12, 180, kind="activation"),
    node("alt-frame", 665, 895, 875, 235, "alt", "", "gray", "frame"),
    node("alt-divider", 665, 1010, 875, 0, kind="divider"),
    label("alt-success", 690, 925, "[modifiedCount = 1]", 185),
    label("alt-race", 690, 1030, "[modifiedCount = 0]", 185),
    label("msg-submit-label", 210, 265, "1. Submit breakdown request", 220),
    label("msg-post-label", 430, 335, "2. POST /api/v1/requests + JWT", 260),
    label("msg-save-label", 820, 405, "3. Insert Pending request", 215),
    label("msg-created-label", 820, 480, "4. Created", 110),
    label("msg-offer-label", 1030, 555, "5. Socket.IO offer", 180),
    label("msg-accept-label", 1030, 625, "6. POST accept", 150),
    label("msg-update-label", 820, 700, "7. Conditional Pending → Accepted update", 290),
    label("msg-result-label", 820, 775, "8. modifiedCount", 150),
    label("msg-win-label", 1080, 920, "9a. HTTP 200: assigned", 215),
    label("msg-owner-label", 250, 955, "9b. Notify owner", 150),
    label("msg-lose-label", 1080, 1030, "10. HTTP 409: already claimed", 250),
]
for i, x in enumerate([185, 485, 785, 1095, 1395]):
    sequence_nodes.append(node("life-anchor-%d" % i, x - 1, 250, 2, 1, kind="anchor"))
    sequence_nodes.append(node("life-end-%d" % i, x - 1, 1135, 2, 1, kind="anchor"))

sequence_edges = [
    edge("life-owner", start=(185, 250), end=(185, 1135), arrow=False, dashed=True, color=LIGHT_LINE),
    edge("life-client", start=(485, 250), end=(485, 1135), arrow=False, dashed=True, color=LIGHT_LINE),
    edge("life-api", start=(785, 250), end=(785, 1135), arrow=False, dashed=True, color=LIGHT_LINE),
    edge("life-db", start=(1095, 250), end=(1095, 1135), arrow=False, dashed=True, color=LIGHT_LINE),
    edge("life-mechanic", start=(1395, 250), end=(1395, 1135), arrow=False, dashed=True, color=LIGHT_LINE),
    edge("seq-submit", start=(185, 300), end=(485, 300)),
    edge("seq-post", start=(485, 370), end=(785, 370)),
    edge("seq-insert", start=(785, 445), end=(1095, 445)),
    edge("seq-created", start=(1095, 520), end=(785, 520), arrow=True, dashed=True, arrow_style="open"),
    edge("seq-offer", start=(785, 595), end=(1395, 595)),
    edge("seq-accept", start=(1395, 665), end=(785, 665)),
    edge("seq-update", start=(785, 745), end=(1095, 745)),
    edge("seq-result", start=(1095, 820), end=(785, 820), arrow=True, dashed=True, arrow_style="open"),
    edge("seq-win", start=(785, 965), end=(1395, 965)),
    edge("seq-owner-event", start=(785, 987), end=(185, 987), dashed=True, arrow_style="open"),
    edge("seq-conflict", start=(785, 1070), end=(1395, 1070)),
]
sequence = p(
    "ORVBA | Sequence: Atomic Broadcast Acceptance", 1600, 1200,
    "Sequence diagram reads from top to bottom. Solid arrows are calls/events; dashed arrows are responses/notifications. The alt frame separates race outcomes.",
    sequence_nodes, sequence_edges,
)


lifecycle = p(
    "ORVBA | Engineering Lifecycle and Course Alignment", 1800, 890,
    "Course concepts mapped to actual ORVBA artifacts. This is a traceability view, not evidence of a particular team methodology or sign-off.",
    [
        card("phase-req", 70, 220, 245, 360, "1. SPECIFY",
             "Course: Lectures 1-3;\nTutorials 1-2\n\nStakeholders + FR/NFR\nScope and acceptance evidence\n\nORVBA: report matrix\nGaps: official rubric and\nstakeholder sign-off", "blue"),
        card("phase-model", 355, 220, 245, 360, "2. MODEL",
             "Course: Lecture 4;\nLectures 5-7; Tutorials 3-5\n\nUse cases, activity flow,\nentity relationships,\ncardinalities, sequence\n\nORVBA: editable Draw.io set", "purple"),
        card("phase-design", 640, 220, 245, 360, "3. DESIGN",
             "Course: Lecture 8;\nArchitecture patterns\n\nClient-server components,\nresponsibilities, interfaces,\nand data flow\n\nORVBA: React + Express +\nservices + MongoDB", "teal"),
        card("phase-build", 925, 220, 245, 360, "4. IMPLEMENT",
             "Course: UML-to-Code;\nLecture 9 patterns\n\nMap responsibilities to\nmodules, routes, models,\nstate transitions\n\nORVBA: JS/JSX + Mongoose", "amber"),
        card("phase-test", 1210, 220, 245, 360, "5. VERIFY",
             "Course: Lectures 10-11\n\nBlack-box/integration tests,\nrole checks, limits, race\nconditions, build\n\nORVBA: 20 app + 7 config\ntests defined; current local\nMongoDB suite unavailable", "red"),
        card("phase-release", 1495, 220, 245, 360, "6. DEPLOY / EVOLVE",
             "Course: process evolution\n\nCI, deployment, monitoring,\nfeedback, refinement\n\nORVBA: Render/Atlas setup\nis documented, not live;\nfix remaining risks", "gray"),
        node("systems-note", 210, 660, 1380, 100, "COURSE SCOPE BOUNDARY",
             "The attached C/Linux systems-programming lectures/tutorials cover file I/O, processes/IPC, sockets/event loops, and threads. They are separate from this Node.js web project and are not represented as implemented features.", "gray", "note"),
        label("refine-label", 690, 610, "feedback refines requirements", 275),
    ],
    [
        edge("req-model", "phase-req", "phase-model", (1, .5), (0, .5)),
        edge("model-design", "phase-model", "phase-design", (1, .5), (0, .5)),
        edge("design-build", "phase-design", "phase-build", (1, .5), (0, .5)),
        edge("build-test", "phase-build", "phase-test", (1, .5), (0, .5)),
        edge("test-release", "phase-test", "phase-release", (1, .5), (0, .5)),
        edge("feedback", start=(1490, 610), end=(190, 610), via=[(1490, 630), (190, 630)],
             arrow=True, dashed=True, color="#7865A5", arrow_style="open"),
    ],
)


DIAGRAMS = [
    ("ORVBA_Architecture.drawio", "ORVBA_Architecture.png", [architecture]),
    ("ORVBA_ERD.drawio", "ORVBA_ERD.png", [erd_core, billing, supporting]),
    ("ORVBA_Workflow.drawio", "ORVBA_Workflow.png", [workflow]),
    ("ORVBA_Use_Cases.drawio", "ORVBA_Use_Cases.png", [use_cases]),
    ("ORVBA_Acceptance_Sequence.drawio", "ORVBA_Acceptance_Sequence.png", [sequence]),
    ("ORVBA_Engineering_Lifecycle.drawio", "ORVBA_Engineering_Lifecycle.png", [lifecycle]),
]


def drawio_style(shape, color="blue"):
    accent, fill = PALETTE[color]
    if shape == "card":
        return "rounded=1;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;" % (fill, accent)
    if shape == "action":
        return "rounded=1;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;" % (fill, accent)
    if shape == "ellipse":
        return "ellipse;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;" % (fill, accent)
    if shape == "diamond":
        return "rhombus;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;" % (fill, accent)
    if shape == "actor":
        return "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=15;fontColor=%s;" % INK
    if shape == "start":
        return "ellipse;whiteSpace=wrap;html=1;fillColor=#1F2937;strokeColor=#1F2937;"
    if shape == "final":
        return "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=3;"
    if shape == "label":
        return "rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fontSize=13;fontColor=%s;fillColor=#FFFFFF;strokeColor=#CFD8E3;" % INK
    if shape in ("note",):
        return "rounded=1;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;" % (fill, accent)
    if shape == "boundary":
        return "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=%s;strokeWidth=2;dashed=1;fontSize=18;fontStyle=1;verticalAlign=top;spacingTop=8;align=left;" % accent
    if shape == "participant":
        return "rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fontSize=16;fontStyle=1;fontColor=#FFFFFF;fillColor=%s;strokeColor=%s;" % (accent, accent)
    if shape == "activation":
        return "rounded=0;whiteSpace=wrap;html=1;fillColor=#DCE6F1;strokeColor=#7E91A6;"
    if shape == "frame":
        return "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#5C6B7A;strokeWidth=2;"
    if shape in ("anchor", "divider"):
        return "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=none;"
    return "rounded=0;whiteSpace=wrap;html=1;fillColor=%s;strokeColor=%s;" % (fill, accent)


def add_drawio_node(root, item):
    kind = item["kind"]
    if kind in ("anchor", "divider", "activation"):
        shape = "rect"
    else:
        shape = kind
    if kind in ("card", "action", "note"):
        accent, fill = PALETTE[item["color"]]
        base = ET.SubElement(root, "mxCell", {
            "id": item["id"], "value": "", "style": drawio_style("card", item["color"]),
            "vertex": "1", "parent": "1",
        })
        ET.SubElement(base, "mxGeometry", {
            "x": str(item["x"]), "y": str(item["y"]), "width": str(item["w"]),
            "height": str(item["h"]), "as": "geometry",
        })
        head = ET.SubElement(root, "mxCell", {
            "id": item["id"] + "-title", "value": html.escape(item["title"]),
            "style": "rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;spacingLeft=12;fontSize=17;fontStyle=1;fontColor=#FFFFFF;fillColor=%s;strokeColor=%s;" % (accent, accent),
            "vertex": "1", "parent": "1",
        })
        ET.SubElement(head, "mxGeometry", {
            "x": str(item["x"] + 1), "y": str(item["y"] + 1), "width": str(item["w"] - 2),
            "height": "43", "as": "geometry",
        })
        if item["body"]:
            body = ET.SubElement(root, "mxCell", {
                "id": item["id"] + "-body", "value": html.escape(item["body"]),
                "style": "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;fontSize=14;fontColor=%s;strokeColor=none;fillColor=none;" % INK,
                "vertex": "1", "parent": "1",
            })
            ET.SubElement(body, "mxGeometry", {
                "x": str(item["x"] + 8), "y": str(item["y"] + 49), "width": str(item["w"] - 16),
                "height": str(item["h"] - 55), "as": "geometry",
            })
        return
    cell = ET.SubElement(root, "mxCell", {
        "id": item["id"], "value": html.escape(item["title"] or item["body"]),
        "style": drawio_style(shape, item["color"]), "vertex": "1", "parent": "1",
    })
    ET.SubElement(cell, "mxGeometry", {
        "x": str(item["x"]), "y": str(item["y"]), "width": str(item["w"]),
        "height": str(item["h"]), "as": "geometry",
    })
    if kind == "final":
        inner = ET.SubElement(root, "mxCell", {
            "id": item["id"] + "-inner", "value": "",
            "style": "ellipse;whiteSpace=wrap;html=1;fillColor=#1F2937;strokeColor=#1F2937;",
            "vertex": "1", "parent": "1",
        })
        ET.SubElement(inner, "mxGeometry", {
            "x": str(item["x"] + 12), "y": str(item["y"] + 12), "width": str(item["w"] - 24),
            "height": str(item["h"] - 24), "as": "geometry",
        })


def add_drawio_edge(root, item):
    color = item["color"]
    edge_layout = "orthogonalEdgeStyle" if item["source"] or item["target"] else "none"
    style = "edgeStyle=%s;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=%s;strokeWidth=%s;" % (
        edge_layout, color, item["width"])
    if item["arrow"]:
        arrow = "open" if item["arrow_style"] == "open" else "block"
        style += "endArrow=%s;endFill=%s;" % (arrow, "0" if arrow == "open" else "1")
    else:
        style += "endArrow=none;endFill=0;"
    if item["dashed"]:
        style += "dashed=1;"
    attributes = {"id": item["id"], "value": "", "style": style, "edge": "1", "parent": "1"}
    if item["source"]:
        attributes["source"] = item["source"]
    if item["target"]:
        attributes["target"] = item["target"]
    cell = ET.SubElement(root, "mxCell", attributes)
    geometry = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
    if item["source"]:
        style += "exitX=%s;exitY=%s;exitDx=0;exitDy=0;" % item["src"]
        cell.set("style", style)
    if item["target"]:
        style += "entryX=%s;entryY=%s;entryDx=0;entryDy=0;" % item["dst"]
        cell.set("style", style)
    if item["start"] and item["end"]:
        ET.SubElement(geometry, "mxPoint", {"x": str(item["start"][0]), "y": str(item["start"][1]), "as": "sourcePoint"})
        ET.SubElement(geometry, "mxPoint", {"x": str(item["end"][0]), "y": str(item["end"][1]), "as": "targetPoint"})
    if item["via"]:
        points = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in item["via"]:
            ET.SubElement(points, "mxPoint", {"x": str(x), "y": str(y)})


def make_drawio(filename, pages):
    workbook = ET.Element("mxfile", {
        "host": "app.diagrams.net", "modified": "2026-12-05T00:00:00.000Z",
        "agent": "ORVBA report generator", "version": "24.7.17", "type": "device",
    })
    for index, page in enumerate(pages):
        diagram = ET.SubElement(workbook, "diagram", {
            "id": page["name"].replace(" ", "_").replace("|", "").replace(":", ""),
            "name": page["name"],
        })
        model = ET.SubElement(diagram, "mxGraphModel", {
            "dx": str(page["width"]), "dy": str(page["height"]), "grid": "1", "gridSize": "10",
            "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1", "fold": "1",
            "page": "1", "pageScale": "1", "pageWidth": str(page["width"]),
            "pageHeight": str(page["height"]), "math": "0", "shadow": "0",
        })
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", {"id": "0"})
        ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
        ET.SubElement(root, "mxCell", {
            "id": "page-title", "value": html.escape(page["name"]),
            "style": "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=26;fontStyle=1;fontColor=#FFFFFF;fillColor=#19385D;strokeColor=#19385D;spacingLeft=28;",
            "vertex": "1", "parent": "1",
        })
        title_geom = root[-1]
        ET.SubElement(title_geom, "mxGeometry", {"x": "0", "y": "0", "width": str(page["width"]), "height": "82", "as": "geometry"})
        ET.SubElement(root, "mxCell", {
            "id": "page-subtitle", "value": html.escape(page["subtitle"]),
            "style": "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=14;fontColor=#536477;fillColor=#FFFFFF;strokeColor=none;spacingLeft=28;",
            "vertex": "1", "parent": "1",
        })
        ET.SubElement(root[-1], "mxGeometry", {"x": "0", "y": "86", "width": str(page["width"]), "height": "56", "as": "geometry"})
        for item in page["nodes"]:
            if item["kind"] in ("boundary", "frame"):
                add_drawio_node(root, item)
        for item in page["edges"]:
            add_drawio_edge(root, item)
        for item in page["nodes"]:
            if item["kind"] not in ("boundary", "frame", "label", "divider", "anchor"):
                add_drawio_node(root, item)
        for item in page["nodes"]:
            if item["kind"] == "divider":
                line = ET.SubElement(root, "mxCell", {
                    "id": item["id"], "value": "",
                    "style": "edgeStyle=none;html=1;strokeColor=#AAB8C8;strokeWidth=2;",
                    "edge": "1", "parent": "1",
                })
                geometry = ET.SubElement(line, "mxGeometry", {"relative": "1", "as": "geometry"})
                ET.SubElement(geometry, "mxPoint", {"x": str(item["x"]), "y": str(item["y"]), "as": "sourcePoint"})
                ET.SubElement(geometry, "mxPoint", {"x": str(item["x"] + item["w"]), "y": str(item["y"] + item["h"]), "as": "targetPoint"})
        for item in page["nodes"]:
            if item["kind"] == "label":
                add_drawio_node(root, item)
        ET.SubElement(root, "mxCell", {
            "id": "footer", "value": "ORVBA • Editable Draw.io source • Team 39",
            "style": "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=12;fontColor=#536477;fillColor=#EFF3F7;strokeColor=none;spacingLeft=24;",
            "vertex": "1", "parent": "1",
        })
        ET.SubElement(root[-1], "mxGeometry", {
            "x": "0", "y": str(page["height"] - 42), "width": str(page["width"]),
            "height": "42", "as": "geometry",
        })
    ET.indent(workbook, space="  ")
    ET.ElementTree(workbook).write(os.path.join(ROOT, filename), encoding="utf-8", xml_declaration=True)


def font(size, bold=False):
    path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    try:
        return ImageFont.truetype(path, size * SCALE)
    except OSError:
        return ImageFont.load_default()


def scaled(point):
    return (int(point[0] * SCALE), int(point[1] * SCALE))


def anchor_point(item, rel):
    return (item["x"] + item["w"] * rel[0], item["y"] + item["h"] * rel[1])


def wrap_lines(draw, value, max_width, font_obj):
    output = []
    for paragraph in value.splitlines() or [""]:
        if not paragraph:
            output.append("")
            continue
        words = paragraph.split()
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if line and draw.textlength(trial, font=font_obj) > max_width * SCALE:
                output.append(line)
                line = word
            else:
                line = trial
        if line:
            output.append(line)
    return output


def draw_text_centered(draw, rect, text, font_obj, color):
    x, y, w, h = rect
    lines = wrap_lines(draw, text, w - 24, font_obj)
    line_height = font_obj.size + 5 * SCALE
    total = len(lines) * line_height
    current = (y * SCALE + (h * SCALE - total) / 2)
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font_obj)
        draw.text((x * SCALE + (w * SCALE - (box[2] - box[0])) / 2, current),
                  line, fill=color, font=font_obj)
        current += line_height


def render_edge(draw, diagram, item):
    if item["start"] and item["end"]:
        points = [item["start"]] + item["via"] + [item["end"]]
    else:
        by_id = {n["id"]: n for n in diagram["nodes"]}
        points = [anchor_point(by_id[item["source"]], item["src"])]
        points.extend(item["via"])
        points.append(anchor_point(by_id[item["target"]], item["dst"]))
    pts = [scaled(point) for point in points]
    line_width = max(2, item["width"] * SCALE)
    for a, b in zip(pts, pts[1:]):
        if item["dashed"]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = max(1, (dx * dx + dy * dy) ** .5)
            ux, uy = dx / length, dy / length
            pos = 0
            while pos < length:
                stop = min(pos + 12 * SCALE, length)
                draw.line((a[0] + ux * pos, a[1] + uy * pos,
                           a[0] + ux * stop, a[1] + uy * stop),
                          fill=item["color"], width=line_width)
                pos += 21 * SCALE
        else:
            draw.line((a, b), fill=item["color"], width=line_width)
    if item["arrow"] and len(pts) >= 2:
        p1, p2 = pts[-2], pts[-1]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        length = max(1, (dx * dx + dy * dy) ** .5)
        ux, uy = dx / length, dy / length
        size = 10 * SCALE
        base = (p2[0] - ux * size, p2[1] - uy * size)
        perp = (-uy * size * .55, ux * size * .55)
        tip = p2
        left = (base[0] + perp[0], base[1] + perp[1])
        right = (base[0] - perp[0], base[1] - perp[1])
        if item["arrow_style"] == "open":
            draw.line((left, tip, right), fill=item["color"], width=line_width)
        else:
            draw.polygon([tip, left, right], fill=item["color"])


def draw_node(draw, item):
    x, y, w, h = item["x"] * SCALE, item["y"] * SCALE, item["w"] * SCALE, item["h"] * SCALE
    kind = item["kind"]
    accent, fill = PALETTE[item["color"]]
    if kind in ("card", "action", "note"):
        draw.rounded_rectangle((x, y, x + w, y + h), radius=13 * SCALE, fill=fill, outline=accent, width=2 * SCALE)
        header_h = min(45 * SCALE, h)
        draw.rounded_rectangle((x + SCALE, y + SCALE, x + w - SCALE, y + header_h + 5 * SCALE),
                               radius=12 * SCALE, fill=accent)
        draw.rectangle((x + SCALE, y + header_h - 6 * SCALE, x + w - SCALE, y + header_h + 5 * SCALE), fill=accent)
        draw.text((x + 14 * SCALE, y + 9 * SCALE), item["title"], font=font(17, True), fill=WHITE)
        if item["body"]:
            body_font = font(14)
            lines = wrap_lines(draw, item["body"], item["w"] - 26, body_font)
            line_height = 20 * SCALE
            current = y + header_h + 16 * SCALE
            for line in lines:
                draw.text((x + 13 * SCALE, current), line, font=body_font, fill=INK)
                current += line_height
    elif kind == "label":
        text = item["body"] or item["title"]
        draw.rounded_rectangle((x, y, x + w, y + h), radius=6 * SCALE, fill=WHITE, outline="#CFD8E3", width=2 * SCALE)
        draw_text_centered(draw, (item["x"], item["y"], item["w"], item["h"]), text, font(13), INK)
    elif kind == "ellipse":
        draw.ellipse((x, y, x + w, y + h), fill=fill, outline=accent, width=3 * SCALE)
        draw_text_centered(draw, (item["x"], item["y"], item["w"], item["h"]),
                           item["title"] + ("\n" + item["body"] if item["body"] else ""), font(15, True), INK)
    elif kind == "diamond":
        points = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        draw.polygon(points, fill=PALETTE["purple"][1], outline=PALETTE["purple"][0])
        draw.line(points + [points[0]], fill=PALETTE["purple"][0], width=3 * SCALE)
        draw_text_centered(draw, (item["x"] + 20, item["y"] + 20, item["w"] - 40, item["h"] - 40),
                           item["title"], font(14, True), INK)
    elif kind == "start":
        draw.ellipse((x, y, x + w, y + h), fill=INK, outline=INK)
    elif kind == "final":
        draw.ellipse((x, y, x + w, y + h), fill=WHITE, outline=INK, width=4 * SCALE)
        draw.ellipse((x + 11 * SCALE, y + 11 * SCALE, x + w - 11 * SCALE, y + h - 11 * SCALE), fill=INK)
    elif kind == "actor":
        cx = x + w / 2
        draw.ellipse((cx - 15 * SCALE, y + 6 * SCALE, cx + 15 * SCALE, y + 36 * SCALE), outline=INK, width=3 * SCALE)
        draw.line((cx, y + 36 * SCALE, cx, y + 82 * SCALE), fill=INK, width=3 * SCALE)
        draw.line((cx - 24 * SCALE, y + 51 * SCALE, cx + 24 * SCALE, y + 51 * SCALE), fill=INK, width=3 * SCALE)
        draw.line((cx, y + 82 * SCALE, cx - 22 * SCALE, y + 108 * SCALE), fill=INK, width=3 * SCALE)
        draw.line((cx, y + 82 * SCALE, cx + 22 * SCALE, y + 108 * SCALE), fill=INK, width=3 * SCALE)
        draw_text_centered(draw, (item["x"], item["y"] + 105, item["w"], item["h"] - 105), item["title"], font(14, True), INK)
    elif kind == "participant":
        draw.rounded_rectangle((x, y, x + w, y + h), radius=10 * SCALE, fill=accent, outline=accent, width=2 * SCALE)
        draw_text_centered(draw, (item["x"], item["y"], item["w"], item["h"]), item["title"], font(15, True), WHITE)
    elif kind == "activation":
        draw.rectangle((x, y, x + w, y + h), fill="#DCE6F1", outline="#7E91A6", width=2 * SCALE)
    elif kind == "boundary":
        draw.rectangle((x, y, x + w, y + h), outline=accent, width=2 * SCALE)
        draw.rectangle((x, y, x + w, y + 38 * SCALE), fill="#F2F4F7", outline=accent, width=2 * SCALE)
        draw.text((x + 14 * SCALE, y + 7 * SCALE), item["title"], font=font(17, True), fill=INK)
    elif kind == "frame":
        draw.rectangle((x, y, x + w, y + h), outline="#5C6B7A", width=2 * SCALE)
        draw.rectangle((x, y, x + 80 * SCALE, y + 32 * SCALE), fill="#FFFFFF", outline="#5C6B7A", width=2 * SCALE)
        draw.text((x + 10 * SCALE, y + 4 * SCALE), item["title"], font=font(13, True), fill=INK)
    elif kind == "divider":
        draw.line((x, y, x + w, y + h), fill=LIGHT_LINE, width=2 * SCALE)


def render_png(filename, diagram):
    width, height = diagram["width"], diagram["height"]
    img = Image.new("RGB", (width * SCALE, height * SCALE), WHITE)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, width * SCALE, 82 * SCALE), fill="#19385D")
    draw.text((28 * SCALE, 19 * SCALE), diagram["name"], font=font(25, True), fill=WHITE)
    subtitle_font = font(14)
    for i, line in enumerate(wrap_lines(draw, diagram["subtitle"], width - 65, subtitle_font)):
        draw.text((28 * SCALE, (95 + i * 19) * SCALE), line, font=subtitle_font, fill=MUTED)
    draw.rectangle((0, (height - 42) * SCALE, width * SCALE, height * SCALE), fill="#EFF3F7")
    draw.text((24 * SCALE, (height - 34) * SCALE), "ORVBA  |  Editable Draw.io source  |  Team 39", font=font(12), fill=MUTED)
    for item in diagram["nodes"]:
        if item["kind"] in ("boundary", "frame"):
            draw_node(draw, item)
    for item in diagram["edges"]:
        render_edge(draw, diagram, item)
    for item in diagram["nodes"]:
        if item["kind"] not in ("boundary", "frame", "label", "divider", "anchor"):
            draw_node(draw, item)
    for item in diagram["nodes"]:
        if item["kind"] == "divider":
            draw_node(draw, item)
    for item in diagram["nodes"]:
        if item["kind"] == "label":
            draw_node(draw, item)
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    img.save(os.path.join(EXPORTS, filename), optimize=True)


def main():
    os.makedirs(EXPORTS, exist_ok=True)
    for drawio_file, png_file, pages in DIAGRAMS:
        make_drawio(drawio_file, pages)
        render_png(png_file, pages[0])
        if drawio_file == "ORVBA_ERD.drawio":
            render_png("ORVBA_Billing_References.png", pages[1])
            render_png("ORVBA_Supporting_Records.png", pages[2])


if __name__ == "__main__":
    main()
