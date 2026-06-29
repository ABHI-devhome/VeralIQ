def generate_coach_feedback(report: dict, weather: str) -> str:
    """
    Simulates a Gemini-like AI assistant (like in Forza Horizon).
    Provides personalized feedback based on driving stats and current weather.
    """
    hard_brakes = report['hard_brake_count']
    score = report['driving_score']
    points = report.get('earned_points', 0)
    
    greeting = f"Hey driver! Your overall score today was {score}/100. "
    
    if hard_brakes == 0:
        feedback = "Your driving was incredibly smooth today, great job! "
    else:
        feedback = f"I noticed you had {hard_brakes} instances of hard braking. "
        if weather == "Sunny":
            feedback += "While it's sunny and visibility is good, hard braking is still quite risky and bad for fuel efficiency. "
        elif weather == "Rainy":
            feedback += "On a rainy day like today, a hard brake could cause your car to slip or roll over (very deadly!). Please be careful! "
            
    points_msg = f"\nYou earned {points} Driver Points on this trip! Keep it up to level up your driver ranking."
    
    return greeting + feedback + points_msg
