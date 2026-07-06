public with sharing class CustomLLMService {

    @AuraEnabled(cacheable=false)
    public static String askLLM(String recordId, String prompt) {

        // Step 1: Get the Lead record fields we want to send as context
        Lead lead = [
            SELECT Name, Company, Industry, Status, LeadSource
            FROM Lead
            WHERE Id = :recordId
            LIMIT 1
        ];

        // Step 2: Build the JSON body to send to the API
        Map<String, Object> body = new Map<String, Object>{
            'prompt'      => prompt,
            'record_id'   => recordId,
            'crm_context' => new Map<String, Object>{
                'name'     => lead.Name,
                'company'  => lead.Company,
                'industry' => lead.Industry,
                'status'   => lead.Status,
                'source'   => lead.LeadSource
            }
        };

        // Step 3: Build the HTTP request
        HttpRequest req = new HttpRequest();
        req.setEndpoint('callout:Custom_LLM/ask');
        req.setMethod('POST');
        req.setHeader('Content-Type', 'application/json');
        req.setHeader('x-api-key', 'salesforce-ai-key-2026');
        req.setBody(JSON.serialize(body));
        req.setTimeout(60000);

        // Step 4: Send it
        HttpResponse res = new Http().send(req);

        // Step 5: Handle errors
        if (res.getStatusCode() != 200) {
            throw new AuraHandledException(
                'API Error ' + res.getStatusCode() + ': ' + res.getBody()
            );
        }

        // Step 6: Parse and return the AI text
        Map<String, Object> result =
            (Map<String, Object>) JSON.deserializeUntyped(res.getBody());
        return (String) result.get('text');
    }
}
