import { useRef } from "react"

export type Message = {
    file: string,
    id: string,
    message: string
}

export type MessageBuilderStateAndMethod = {
    setMessage: (file: string, id: string, message: string) => void
    getMessage: (file: string, id: string) => string
}

export const useMessageBuilder = (): MessageBuilderStateAndMethod => {
    const messagesRef = useRef<Message[]>([])

    const setMessage = (file: string, id: string, message: string) => {
        if (messagesRef.current.find(x => { return x.file == file && x.id == id })) {
            console.warn("duplicate message is registerd", file, id, message)
        } else {
            messagesRef.current.push({ file, id, message })
        }
    }
    const getMessage = (file: string, id: string) => {
        const message = messagesRef.current.find(x => { return x.file == file && x.id == id });
        return message?.message || "未知消息";
    }
    return {
        setMessage,
        getMessage
    }
}