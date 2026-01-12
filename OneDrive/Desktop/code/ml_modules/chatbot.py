def get_doctor_response(message):
    """
    Simulated AI Doctor response generator.
    Uses keyword matching to provide helpful, clinically-sound advice.
    """
    msg = message.lower()
    
    responses = {
        'sleep': "Sleep issues are common. Try to establish a consistent bedtime routine, limit screen time an hour before bed, and create a calming environment. If the child wakes up frequently, check for sensory discomfort.",
        'food': "Picky eating is often sensory-related. Introduce new foods slowly, alongside favorites. Don't force them to eat. Consult a nutritionist if you're worried about nutritional intake.",
        'eat': "Picky eating is often sensory-related. Introduce new foods slowly, alongside favorites. Don't force them to eat. Consult a nutritionist if you're worried about nutritional intake.",
        'hungry': "Picky eating is often sensory-related. Introduce new foods slowly, alongside favorites. Don't force them to eat. Consult a nutritionist if you're worried about nutritional intake.",
        'tantrum': "Meltdowns often happen when a child is overwhelmed. Ensure safety, reduce sensory input (dim lights, quiet), and wait it out. Afterwards, try to identify the trigger.",
        'angry': "Meltdowns often happen when a child is overwhelmed. Ensure safety, reduce sensory input (dim lights, quiet), and wait it out. Afterwards, try to identify the trigger.",
        'school': "School transitions can be tough. Use visual schedules to explain the day. Communicate with the teacher about your child's specific sensory needs and triggers.",
        'social': "Social skills take time. Practice turn-taking games at home. Parallel play (playing next to other kids) is a great first step before interactive play.",
        'play': "Play is how children learn! Follow their lead. If they line up toys, line them up too. Join their world before asking them to join yours.",
        'hello': "Hello! I am your AI assistant. I can help answer questions about daily routines, behavior, sleep, or diet. What's on your mind?",
        'hi': "Hi there! How can I support you and your child today?",
    }
    
    # Default response
    fallback = "That is an important question. While I'm an AI and not a real doctor, I suggest keeping a log of when this happens to show a specialist. Is there anything specific about sleep, food, or behavior you'd like to ask?"
    
    for key, response in responses.items():
        if key in msg:
            return response
            
    return fallback
