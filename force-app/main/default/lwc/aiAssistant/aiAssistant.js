import { LightningElement, api, track } from 'lwc';
import askLLM from '@salesforce/apex/CustomLLMService.askLLM';

export default class AiAssistant extends LightningElement {
    @api recordId;            // Salesforce passes the current record's ID automatically
    @track prompt = '';
    @track response = '';
    @track loading = false;

    handleInput(event) {
        this.prompt = event.target.value;
    }

    async handleAsk() {
        if (!this.prompt.trim()) return;
        this.loading = true;
        this.response = '';
        try {
            this.response = await askLLM({
                recordId: this.recordId,
                prompt: this.prompt
            });
        } catch (err) {
            this.response = 'Error: ' + (err.body?.message || err.message);
        } finally {
            this.loading = false;
        }
    }
}