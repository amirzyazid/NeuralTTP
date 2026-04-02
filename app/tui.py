from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, Input, Button, RichLog
from rich.text import Text
from .services.tfidf_search import tfidf_search_service
import logging

# Disable logging output to console
logging.getLogger().setLevel(logging.CRITICAL)
logger = logging.getLogger(__name__)

class ScrollableLog(RichLog):
    """A RichLog that can receive focus for scrolling."""
    can_focus = True

class Dashboard(Static):
    def compose(self) -> ComposeResult:
        yield Static("[b]MITRE API Dashboard[/b]", id="title")
        yield Static("Status: [green]Online[/green]", id="status")
        yield Static("Techniques: Loading...", id="records")
        yield Static("Last Search: -", id="last_update")

class PromptSection(Container):
    def compose(self) -> ComposeResult:
        with Vertical():
            yield Input(placeholder="Enter your prompt here... (Press Enter to submit)", id="prompt_input")
            yield Button("Submit", id="submit_btn", variant="primary")
            yield Static("[b]Response:[/b]", id="response_label")
            yield ScrollableLog(id="response_log", wrap=True)

class MitreTUIApp(App):
    CSS = """
    Dashboard {
        height: auto;
        border: solid $primary;
        margin: 0 0 1 0;
    }
    
    PromptSection {
        height: 1fr;
        border: solid $accent;
        padding: 1;
        layout: vertical;
    }
    
    #prompt_input {
        margin: 0 0 1 0;
        width: 100%;
        height: auto;
    }
    
    #submit_btn {
        margin: 0 0 1 0;
        width: auto;
    }
    
    #response_label {
        margin: 0 0 0 0;
        height: auto;
    }
    
    #response_log {
        height: 1fr;
        width: 100%;
        border: solid green;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("page_up", "scroll_up", "Scroll Up"),
        ("page_down", "scroll_down", "Scroll Down"),
        ("n", "new_prompt", "New Prompt"),
    ]

    def action_new_prompt(self) -> None:
        """Refocus the input for a new prompt."""
        self.query_one("#prompt_input", Input).focus()

    def compose(self) -> ComposeResult:
        yield Header()
        yield Dashboard(id="dashboard")
        yield PromptSection(id="prompt_section")
        yield Footer()

    async def on_mount(self) -> None:
        # Focus the prompt input when the app starts
        prompt_input = self.query_one("#prompt_input", Input)
        prompt_input.focus()
    
    def action_scroll_up(self) -> None:
        """Scroll up in the response log."""
        try:
            log = self.query_one("#response_log", ScrollableLog)
            log.scroll_up()
        except:
            pass
    
    def action_scroll_down(self) -> None:
        """Scroll down in the response log."""
        try:
            log = self.query_one("#response_log", ScrollableLog)
            log.scroll_down()
        except:
            pass
    
    def on_mouse_scroll(self, event) -> None:
        """Handle mouse wheel/trackpad scrolling."""
        try:
            log = self.query_one("#response_log", ScrollableLog)
            if event.y > 15:
                if event.button == "up":
                    log.scroll_up(3)
                elif event.button == "down":
                    log.scroll_down(3)
        except:
            pass

    def _submit_prompt(self) -> None:
        """Submit the prompt and display response."""
        prompt_input = self.query_one("#prompt_input", Input)
        response_log = self.query_one("#response_log", ScrollableLog)
        prompt = prompt_input.value.strip()
        
        if prompt:
            response_log.write(f"\n{'='*70}")
            response_log.write(f"Searching: {prompt}\n")
            
            try:
                # Query MITRE using TF-IDF semantic search
                results = tfidf_search_service.search(prompt, top_k=5)
                
                # Update dashboard
                dashboard = self.query_one("#records", Static)
                from .services.mitre_data import mitre_service
                technique_count = len(mitre_service.get_techniques())
                dashboard.update(f"Techniques: {technique_count}")
                
                last_update = self.query_one("#last_update", Static)
                last_search_text = prompt[:30] + "..." if len(prompt) > 30 else prompt
                last_update.update(f"Last Search: {last_search_text}")
                
                if results:
                    response_log.write(Text(f"\nFound {len(results)} results:\n", style="yellow"))
                    for i, result in enumerate(results, 1):
                        technique = result["technique"]
                        score = result["similarity_score"]
                        name = technique.get('name', 'N/A')
                        mitre_id = technique.get('mitre_id', 'N/A')
                        desc = technique.get('description', 'N/A')
                        
                        # Strip any markdown links from description
                        import re
                        desc = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', desc)
                        
                        # Use Text objects with explicit colors - no markup parsing
                        title = Text(f"\n{i}. {name}", style="cyan")
                        meta = Text(f"\n   ID: {mitre_id} | Relevance: {score:.2f}", style="green")
                        body = Text(f"\n   {desc}\n", style="white")
                        response_log.write(title)
                        response_log.write(meta)
                        response_log.write(body)
                else:
                    response_log.write(Text("No matches found - try a different query\n", style="yellow"))
            except Exception as e:
                response_log.write(f"Error: {str(e)}\n")
            
            response_log.write(f"{'='*70}\n")
            
            # Keep focus on the response pane for immediate scrolling.
            response_log.scroll_end(animate=False)
            response_log.focus()
            prompt_input.value = ""

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit_btn":
            self._submit_prompt()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key pressed in the input field."""
        if event.input.id == "prompt_input":
            self._submit_prompt()

if __name__ == "__main__":
    MitreTUIApp().run()
