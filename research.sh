#!/bin/bash
# research.sh - Automatically search for best practices before coding
# Uses Exa MCP to find latest research and best practices

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RESEARCH_LOG="$PROJECT_ROOT/.logs/research_$(date +%Y%m%d).md"
RESEARCH_CACHE="$PROJECT_ROOT/.cache/research_cache.json"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🔍 Development Research Tool${NC}"
echo "================================"
echo

# Create directories
mkdir -p "$(dirname "$RESEARCH_LOG")"
mkdir -p "$(dirname "$RESEARCH_CACHE")"

# Initialize research log
cat > "$RESEARCH_LOG" <<EOF
# Development Research Log
**Date:** $(date '+%Y-%m-%d')
**Project:** Bali Visa Assistant Bot
**Purpose:** Auto-search for best practices before coding

---

EOF

# Function to search Exa MCP
search_best_practices() {
    local topic=$1
    local year=${2:-2025}
    local category=${3:-"research paper"}

    echo -e "${YELLOW}Searching:${NC} $topic ($year)"

    # Add to research log
    {
        echo "## Research: $topic"
        echo "**Date:** $(date '+%Y-%m-%d %H:%M:%S')"
        echo "**Year:** $year"
        echo "**Category:** $category"
        echo

        # Use Skill tool to execute Exa MCP search
        if mcp__exa__exa_search \
            --query "$topic best practices $year" \
            --category "$category" \
            --num_results 5 2>&1; then
            echo "✅ Search completed"
        else
            echo "❌ Search failed"
        fi

        echo
        echo "---"
        echo
    } >> "$RESEARCH_LOG"

    echo -e "${GREEN}✅ Added to research log${NC}"
    echo
}

# Main research workflow
main() {
    echo "Starting research workflow..."
    echo

    # Research plan for common software development topics
    local topics=(
        "test-driven development TDD AI-assisted"
        "continuous integration CI/CD automated testing"
        "Python async asyncio performance optimization"
        "Docker containerization best practices security"
        "application monitoring observability Prometheus"
        "incremental development semantic commits"
        "AI-assisted software development workflow Claude"
    )

    echo "Researching $(#topics[@]) topics..."
    echo

    for topic in "${topics[@]}"; do
        search_best_practices "$topic" 2025 "research paper"
    done

    echo -e "${GREEN}================================${NC}"
    echo -e "${GREEN}✅ Research complete!${NC}"
    echo
    echo "📄 Research log: $RESEARCH_LOG"
    echo "💡 Review findings before coding"
    echo
    echo "Next steps:"
    echo "1. Read research log: cat $RESEARCH_LOG"
    echo "2. Extract key insights for your project"
    echo "3. Apply best practices to your code"
    echo "4. Run: ./ralph-next.sh"
}

# Run main
main "$@"
