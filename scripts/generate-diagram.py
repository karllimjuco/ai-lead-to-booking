import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set up canvas
fig, ax = plt.subplots(figsize=(16, 10), facecolor='#0D1117')
ax.set_facecolor('#0D1117')

# Helper to draw rounded box
def draw_node(x, y, w, h, title, subtitle, icon_color, border_color='#30363D', fill_color='#161B22'):
    rect = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.03,rounding_size=0.15",
        facecolor=fill_color,
        edgecolor=border_color,
        linewidth=1.8,
        zorder=3
    )
    ax.add_patch(rect)
    
    # Header tag / icon block
    header_rect = patches.FancyBboxPatch(
        (x + 0.02, y + h - 0.28), w - 0.04, 0.24,
        boxstyle="round,pad=0.01,rounding_size=0.08",
        facecolor=icon_color,
        edgecolor='none',
        zorder=4
    )
    ax.add_patch(header_rect)
    
    # Title in header
    ax.text(x + w/2, y + h - 0.16, title, ha='center', va='center',
            fontsize=10.5, fontweight='bold', color='#FFFFFF', zorder=5, fontfamily='sans-serif')
    
    # Subtitle / Details
    ax.text(x + w/2, y + (h - 0.28)/2, subtitle, ha='center', va='center',
            fontsize=9, color='#C9D1D9', zorder=5, fontfamily='sans-serif')

def draw_arrow(x1, y1, x2, y2, color='#58A6FF', label='', label_pos=(0, 0)):
    ax.annotate(
        '', xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="->,head_width=0.4,head_length=0.6",
            color=color,
            lw=2,
            shrinkA=4,
            shrinkB=4
        ),
        zorder=2
    )
    if label:
        lx = (x1 + x2)/2 + label_pos[0]
        ly = (y1 + y2)/2 + label_pos[1]
        ax.text(lx, ly, label, ha='center', va='center', fontsize=8.5,
                fontweight='bold', color=color,
                bbox=dict(boxstyle="round,pad=0.2", facecolor='#0D1117', edgecolor=color, lw=1),
                zorder=6)

# Title
ax.text(8, 9.4, "n8n Workflow: AI Lead to Booking (Step 1 Architecture)", 
        ha='center', va='center', fontsize=18, fontweight='bold', color='#F0F6FC')
ax.text(8, 9.0, "Zero-cost automated inbound qualification & Telegram deep-link handoff", 
        ha='center', va='center', fontsize=12, color='#8B949E')

# Group 1: Branch A (Intake)
b1_box = patches.FancyBboxPatch(
    (0.5, 6.2), 15, 2.3,
    boxstyle="round,pad=0.1,rounding_size=0.2",
    facecolor='#161B22', edgecolor='#238636', linewidth=1.5, linestyle='--', alpha=0.5, zorder=1
)
ax.add_patch(b1_box)
ax.text(1.0, 8.2, "BRANCH A: Tally Intake & Supabase Persistence", fontsize=11, fontweight='bold', color='#3FB950')

# Nodes Branch A
draw_node(1.0, 6.5, 2.8, 1.4, "Webhook Trigger", "POST /tally-intake\nReceives Tally submission", "#238636")
draw_node(4.8, 6.5, 3.0, 1.4, "Code Node", "Normalize Payload\nExtracts Name, Contact, Svc", "#D97706")
draw_node(8.8, 6.5, 3.0, 1.4, "Supabase Node", "Insert Lead\nTable: leads | status: 'new'", "#2563EB")
draw_node(12.7, 6.5, 2.5, 1.4, "Webhook Response", "Return 200 OK\nCompletes HTTP call", "#6B7280")

# Arrows Branch A
draw_arrow(3.8, 7.2, 4.8, 7.2)
draw_arrow(7.8, 7.2, 8.8, 7.2)
draw_arrow(11.8, 7.2, 12.7, 7.2)

# Group 2: Branch B (Telegram Handshake)
b2_box = patches.FancyBboxPatch(
    (0.5, 0.6), 15, 5.0,
    boxstyle="round,pad=0.1,rounding_size=0.2",
    facecolor='#161B22', edgecolor='#1F6FEB', linewidth=1.5, linestyle='--', alpha=0.5, zorder=1
)
ax.add_patch(b2_box)
ax.text(1.0, 5.3, "BRANCH B: Telegram Bot Deep-Link Handshake & State Transition", fontsize=11, fontweight='bold', color='#58A6FF')

# Nodes Branch B
draw_node(1.0, 3.3, 2.6, 1.4, "Telegram Trigger", "Webhook listener\n(message, callback)", "#0284C7")
draw_node(4.4, 3.3, 2.5, 1.4, "Switch Node", "Route Update\nChecks text prefix", "#7C3AED")

draw_arrow(3.6, 4.0, 4.4, 4.0)

# Switch branches
# Branch 1: /start
draw_node(7.7, 3.8, 2.5, 1.3, "Code: Parse /start", "Extracts lookup_key\nfrom /start payload", "#D97706")
draw_arrow(6.9, 4.2, 7.7, 4.4, label='/start <key>', label_pos=(-0.1, 0.25))

draw_node(10.9, 3.8, 2.6, 1.3, "Code: Lookup & Link", "Finds lead in DB\nstatus -> 'qualifying'", "#D97706")
draw_arrow(10.2, 4.4, 10.9, 4.4)

draw_node(14.0, 3.8, 1.4, 1.3, "IF", "Lead\nFound?", "#EA580C")
draw_arrow(13.5, 4.4, 14.0, 4.4)

# Greeting & Logging
draw_node(11.8, 2.0, 2.7, 1.3, "Telegram Bot", "Send Greeting\nPersonalized template", "#0284C7")
draw_node(11.8, 0.8, 2.7, 1.0, "Code: Log Message", "Insert assistant message\ninto messages table", "#D97706")

draw_arrow(14.7, 3.8, 14.0, 2.7, color='#3FB950', label='True', label_pos=(0.3, 0.1))
draw_arrow(13.1, 2.0, 13.1, 1.8)

# Not Found
draw_node(14.0, 0.8, 1.4, 1.0, "Telegram", "Send 'Not Found'", "#DC2626")
draw_arrow(14.7, 3.8, 14.7, 1.8, color='#F85149', label='False', label_pos=(0.3, 0.0))

# Switch Branch 2 & 3: Placeholders
draw_node(7.7, 2.1, 2.5, 1.1, "NoOp (Step 3)", "Callback Query\n(Inline Buttons)", "#374151")
draw_arrow(6.9, 3.9, 7.7, 2.6, label='callback', label_pos=(-0.2, -0.2))

draw_node(7.7, 0.8, 2.5, 1.0, "NoOp (Step 2)", "Other Messages\n(LLM Dialog)", "#374151")
draw_arrow(6.9, 3.6, 7.7, 1.3, label='other text', label_pos=(-0.2, -0.2))

ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')

plt.tight_layout()
plt.savefig('docs/workflow-diagram.png', dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
print("Successfully generated docs/workflow-diagram.png")
